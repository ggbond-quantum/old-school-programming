"""Machine runtime config, project registry, and multi-project API (M5 C1-C3)."""

import os
import sqlite3
import subprocess
import sys
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server import config, projects, roles
import server.app as app_module
from server.app import create_app

ROLES = Path(__file__).resolve().parents[1] / "roles"

ROLE_TOML = """[role]
id = "{id}"
name = "{name}"
title = "Test Role"
icon = "T"
role = "Do {name} work."
identity = "Test identity."
communication_style = "Brief."
principles = []

[activation]
prepend = []
append = []
persistent_facts = []
"""


def write_role(root: Path, role_id: str, name: str) -> Path:
    """Write a minimal valid role package under ``root/roles/<id>``."""
    package = root / "roles" / role_id
    package.mkdir(parents=True, exist_ok=True)
    (package / "role.toml").write_text(
        ROLE_TOML.format(id=role_id, name=name), encoding="utf-8"
    )
    (package / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
    return package


def make_registry(tmp_path: Path, names: list[str]) -> projects.ProjectRegistry:
    registry = projects.ProjectRegistry(tmp_path / "runtime")
    for name in names:
        root = tmp_path / name
        root.mkdir(exist_ok=True)
        registry.register(root)
    return registry


def test_slugify_normalises_names():
    assert projects.slugify("My Project!") == "my-project"
    assert projects.slugify("  --weird--  ") == "weird"
    assert projects.slugify("") == "project"
    assert projects.slugify("Café 1") == "caf-1"


def test_register_assigns_collision_suffixes(tmp_path):
    registry = projects.ProjectRegistry(tmp_path / "runtime")
    first = tmp_path / "one" / "demo"
    second = tmp_path / "two" / "demo"
    first.mkdir(parents=True)
    second.mkdir(parents=True)

    assert registry.register(first)["id"] == "demo"
    assert registry.register(second)["id"] == "demo-2"
    assert registry.register(first)["id"] == "demo"
    assert [entry["id"] for entry in registry.list()] == ["demo", "demo-2"]


def test_registry_round_trip_and_missing(tmp_path):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    registry = projects.ProjectRegistry(runtime)

    entry = registry.register(root)

    assert set(entry) == {"id", "name", "root", "added_at"}
    assert entry["id"] == "alpha"
    assert entry["root"] == str(root.resolve())
    assert [item["id"] for item in projects.ProjectRegistry(runtime).list()] == [
        "alpha"
    ]
    assert registry.get("alpha")["name"] == "alpha"
    assert registry.get("ghost") is None

    root.rmdir()
    assert registry.list()[0]["missing"] is True

    assert registry.remove("alpha") is True
    assert registry.list() == []
    assert registry.remove("alpha") is False


def test_resolve_prefers_the_requested_id(tmp_path, monkeypatch):
    registry = make_registry(tmp_path, ["alpha", "beta"])
    monkeypatch.setenv("OSP_PROJECT", "beta")

    project = registry.resolve("alpha")

    assert project.id == "alpha"
    assert project.root == (tmp_path / "alpha").resolve()
    assert project.roles_dir == project.root / "roles"
    assert project.db_path == project.root / ".osp" / "roles.db"


def test_resolve_uses_env_then_the_sole_project(tmp_path, monkeypatch):
    single = make_registry(tmp_path, ["alpha"])
    monkeypatch.delenv("OSP_PROJECT", raising=False)
    assert single.resolve().id == "alpha"

    two = make_registry(tmp_path, ["alpha", "beta"])
    with pytest.raises(projects.ProjectError) as exc:
        two.resolve()
    assert exc.value.status_code == 400
    assert "PROJECT_REQUIRED" in exc.value.detail

    monkeypatch.setenv("OSP_PROJECT", "beta")
    assert two.resolve().id == "beta"


def test_resolve_unknown_id_is_404(tmp_path, monkeypatch):
    registry = make_registry(tmp_path, ["alpha"])
    monkeypatch.delenv("OSP_PROJECT", raising=False)

    with pytest.raises(projects.ProjectError) as exc:
        registry.resolve("ghost")

    assert exc.value.status_code == 404


def test_runtime_config_defaults_and_round_trip(tmp_path):
    runtime = tmp_path / "runtime"

    assert config.DEFAULT_PORT == 6677
    assert config.load_runtime(runtime)["port"] == config.DEFAULT_PORT

    config.save_runtime(runtime, {"version": "0.1.0", "port": 7001, "python": "py"})

    assert config.load_runtime(runtime) == {
        "version": "0.1.0",
        "port": 7001,
        "python": "py",
    }


def test_registry_file_defaults_invalid_json_and_atomic_write(tmp_path):
    runtime = tmp_path / "runtime"

    assert config.load_registry(runtime) == {"version": 1, "projects": []}

    runtime.mkdir()
    (runtime / config.REGISTRY_FILE).write_text("{not json", encoding="utf-8")
    assert config.load_registry(runtime) == {"version": 1, "projects": []}

    config.save_registry(runtime, {"version": 1, "projects": [{"id": "a"}]})

    assert config.load_registry(runtime)["projects"] == [{"id": "a"}]
    assert not (runtime / (config.REGISTRY_FILE + ".tmp")).exists()


def test_registry_write_failure_preserves_original_and_cleans_unique_temp(
    tmp_path, monkeypatch
):
    runtime = tmp_path / "runtime"
    config.save_registry(runtime, {"version": 1, "projects": [{"id": "original"}]})
    path = runtime / config.REGISTRY_FILE
    original = path.read_bytes()
    replacements = []

    def fail_replace(source, target):
        source = Path(source)
        assert source.parent == runtime
        assert source != path
        assert Path(target) == path
        replacements.append(source)
        raise OSError("simulated registry replace failure")

    monkeypatch.setattr(config.os, "replace", fail_replace)
    with pytest.raises(OSError, match="simulated registry replace failure"):
        config.save_registry(runtime, {"version": 1, "projects": [{"id": "replacement"}]})

    assert len(replacements) == 1
    assert path.read_bytes() == original
    assert not replacements[0].exists()
    assert list(runtime.glob(f"{config.REGISTRY_FILE}.tmp-*")) == []


def test_registry_writes_use_distinct_temp_paths(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    path = runtime / config.REGISTRY_FILE
    replacements = []
    real_replace = config.os.replace

    def track_replace(source, target):
        replacements.append((Path(source), Path(target)))
        return real_replace(source, target)

    monkeypatch.setattr(config.os, "replace", track_replace)
    config.save_registry(runtime, {"version": 1, "projects": [{"id": "first"}]})
    config.save_registry(runtime, {"version": 1, "projects": [{"id": "second"}]})

    assert len(replacements) == 2
    sources = [source for source, _ in replacements]
    assert sources[0] != sources[1]
    assert all(source.parent == runtime for source in sources)
    assert all(target == path for _, target in replacements)
    assert not any(source.exists() for source in sources)
    assert list(runtime.glob(f"{config.REGISTRY_FILE}.tmp-*")) == []
    assert config.load_registry(runtime)["projects"] == [{"id": "second"}]


def test_concurrent_process_registers_preserve_projects_and_unique_ids(tmp_path):
    runtime = tmp_path / "runtime"
    roots = tmp_path / "roots"
    count = 6
    for number in range(count):
        (roots / str(number) / "demo").mkdir(parents=True)
    gate = tmp_path / "gate"
    gate.mkdir()
    worker = """
import os
import sys
import time
from server import config
from server.projects import ProjectRegistry

runtime, root, gate, count = sys.argv[1:]
real_load = config.load_registry

def rendezvous_load(directory):
    with open(os.path.join(gate, os.path.basename(os.path.dirname(root))), "x"):
        pass
    deadline = time.monotonic() + 3
    while len(os.listdir(gate)) < int(count) and time.monotonic() < deadline:
        time.sleep(0.01)
    return real_load(directory)

config.load_registry = rendezvous_load
ProjectRegistry(runtime).register(root)
"""
    processes = [
        subprocess.Popen(
            [
                sys.executable,
                "-c",
                worker,
                str(runtime),
                str(roots / str(number) / "demo"),
                str(gate),
                str(count),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        for number in range(count)
    ]
    results = [process.communicate(timeout=15) for process in processes]

    assert [process.returncode for process in processes] == [0] * count, results
    entries = projects.ProjectRegistry(runtime).list()
    assert {entry["root"] for entry in entries} == {
        str((roots / str(number) / "demo").resolve()) for number in range(count)
    }
    assert [entry["id"] for entry in entries] == [
        "demo", "demo-2", "demo-3", "demo-4", "demo-5", "demo-6"
    ]


def test_concurrent_process_register_and_remove_preserve_surviving_projects(tmp_path):
    registry = make_registry(tmp_path, ["alpha", "beta", "keep"])
    runtime = tmp_path / "runtime"
    for name in ("delta", "epsilon"):
        (tmp_path / name).mkdir()
    operations = [
        ("register", str(tmp_path / "delta")),
        ("remove", "alpha"),
        ("register", str(tmp_path / "epsilon")),
        ("remove", "beta"),
    ]
    gate = tmp_path / "gate"
    gate.mkdir()
    worker = """
import os
import sys
import time
from server import config
from server.projects import ProjectRegistry

runtime, action, value, gate, count, marker = sys.argv[1:]
real_load = config.load_registry

def rendezvous_load(directory):
    with open(os.path.join(gate, marker), "x"):
        pass
    deadline = time.monotonic() + 3
    while len(os.listdir(gate)) < int(count) and time.monotonic() < deadline:
        time.sleep(0.01)
    return real_load(directory)

config.load_registry = rendezvous_load
registry = ProjectRegistry(runtime)
if action == "register":
    registry.register(value)
else:
    assert registry.remove(value)
"""
    processes = [
        subprocess.Popen(
            [
                sys.executable,
                "-c",
                worker,
                str(runtime),
                action,
                value,
                str(gate),
                str(len(operations)),
                str(number),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        for number, (action, value) in enumerate(operations)
    ]
    try:
        results = [process.communicate(timeout=15) for process in processes]
    finally:
        for process in processes:
            if process.poll() is None:
                process.kill()
                process.communicate()

    assert [process.returncode for process in processes] == [0] * len(
        operations
    ), results
    entries = registry.list()
    assert {(entry["id"], entry["root"]) for entry in entries} == {
        ("keep", str((tmp_path / "keep").resolve())),
        ("delta", str((tmp_path / "delta").resolve())),
        ("epsilon", str((tmp_path / "epsilon").resolve())),
    }
    assert len(entries) == 3
    assert len({entry["id"] for entry in entries}) == len(entries)


def test_register_and_remove_do_not_lose_each_others_updates(tmp_path, monkeypatch):
    registry = make_registry(tmp_path, ["alpha"])
    beta = tmp_path / "beta"
    beta.mkdir()
    real_load = config.load_registry
    rendezvous = threading.Barrier(2)

    def rendezvous_load(directory):
        try:
            rendezvous.wait(timeout=1)
        except threading.BrokenBarrierError:
            pass
        return real_load(directory)

    monkeypatch.setattr(config, "load_registry", rendezvous_load)
    remover = threading.Thread(target=registry.remove, args=("alpha",))
    registerer = threading.Thread(target=registry.register, args=(beta,))
    remover.start()
    registerer.start()
    remover.join(5)
    registerer.join(5)

    assert not remover.is_alive()
    assert not registerer.is_alive()
    entries = registry.list()
    assert [entry["id"] for entry in entries] == ["beta"]
    assert Path(entries[0]["root"]) == beta.resolve()


def test_runtime_dir_resolution_order(tmp_path, monkeypatch):
    monkeypatch.delenv("OSP_RUNTIME_DIR", raising=False)
    assert config.runtime_dir() is None
    assert config.runtime_dir(tmp_path) == tmp_path

    monkeypatch.setenv("OSP_RUNTIME_DIR", str(tmp_path / "env-runtime"))
    assert config.runtime_dir() == tmp_path / "env-runtime"
    assert config.runtime_dir(tmp_path / "explicit") == tmp_path / "explicit"


def test_serve_port_prefers_env_then_runtime_then_default():
    assert config.serve_port({"port": 7001}, "7002") == 7002
    assert config.serve_port({"port": 7001}, None) == 7001
    assert config.serve_port({"port": "7003"}, "") == 7003
    assert config.serve_port({}, None) == config.DEFAULT_PORT
    assert config.serve_port(None, None) == config.DEFAULT_PORT


def test_legacy_health_reports_mode(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=tmp_path)

    with TestClient(app) as client:
        health = client.get("/api/health").json()
        projects_listing = client.get("/api/projects").json()

    assert health["status"] == "ok"
    assert health["mode"] == "legacy"
    assert health["runtime_dir"] is None
    assert [entry["id"] for entry in projects_listing] == ["default"]


def test_machine_health_and_project_listing(tmp_path):
    runtime = tmp_path / "runtime"
    root_a = tmp_path / "alpha"
    root_b = tmp_path / "beta"
    root_a.mkdir()
    root_b.mkdir()
    write_role(root_a, "dev", "Alpha Dev")
    write_role(root_b, "dev", "Beta Dev")

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        health = client.get("/api/health").json()
        assert health["mode"] == "machine"
        assert health["runtime_dir"] == str(runtime)
        assert health["db"] == str(runtime)
        assert health["projects"] == 0

        first = client.post("/api/projects", json={"root": str(root_a)})
        second = client.post("/api/projects", json={"root": str(root_b)})

        assert first.status_code == 201, first.text
        assert second.status_code == 201, second.text
        assert [entry["id"] for entry in client.get("/api/projects").json()] == [
            "alpha",
            "beta",
        ]
        assert client.get("/api/health").json()["projects"] == 2


def test_machine_projects_are_isolated(tmp_path):
    runtime = tmp_path / "runtime"
    root_a = tmp_path / "alpha"
    root_b = tmp_path / "beta"
    root_a.mkdir()
    root_b.mkdir()
    write_role(root_a, "dev", "Alpha Dev")
    write_role(root_b, "dev", "Beta Dev")
    board = root_a / ".osp" / "kanban.md"
    board.parent.mkdir(parents=True)
    board.write_text(
        "| id | task | status | spec | updated | note |\n"
        "|---|---|---|---|---|---|\n"
        "| K1 | Only alpha | doing | | 2026-10-28T10:00:00 | |\n",
        encoding="utf-8",
    )

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        alpha = client.post("/api/projects", json={"root": str(root_a)}).json()
        beta = client.post("/api/projects", json={"root": str(root_b)}).json()

        assert [role["name"] for role in client.get(
            f"/api/roles?project={alpha['id']}"
        ).json()] == ["Alpha Dev"]
        assert [role["name"] for role in client.get(
            f"/api/roles?project={beta['id']}"
        ).json()] == ["Beta Dev"]

        assert [
            row["task"]
            for row in client.get(f"/api/board?project={alpha['id']}").json()["rows"]
        ] == ["Only alpha"]
        assert client.get(f"/api/board?project={beta['id']}").json()["rows"] == []

        created = client.post(
            f"/api/worklogs?project={alpha['id']}",
            json={"role_id": "dev", "summary": "alpha work"},
        )
        assert created.status_code == 201, created.text
        assert len(client.get(f"/api/worklogs?project={alpha['id']}").json()) == 1
        assert client.get(f"/api/worklogs?project={beta['id']}").json() == []
        assert (root_a / ".osp" / "roles" / "dev" / "worklog.jsonl").is_file()
        assert not (root_b / ".osp" / "roles" / "dev" / "worklog.jsonl").exists()


def test_machine_missing_project_is_400_and_unknown_is_404(tmp_path):
    runtime = tmp_path / "runtime"
    root_a = tmp_path / "alpha"
    root_b = tmp_path / "beta"
    root_a.mkdir()
    root_b.mkdir()

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        client.post("/api/projects", json={"root": str(root_a)})
        client.post("/api/projects", json={"root": str(root_b)})

        required = client.get("/api/roles")
        assert required.status_code == 400
        assert "PROJECT_REQUIRED" in required.json()["detail"]

        unknown = client.get("/api/roles?project=ghost")
        assert unknown.status_code == 404


def test_machine_missing_project_root_is_409_and_recreates_nothing(tmp_path):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    projects.ProjectRegistry(runtime).register(root)
    app = create_app(runtime_dir=runtime)
    root.rmdir()

    with TestClient(app) as client:
        response = client.get("/api/roles?project=alpha")

    assert response.status_code == 409
    assert response.json()["detail"].startswith("PROJECT_MISSING:")
    assert not root.exists()
    assert not (root / ".osp").exists()
    assert not (root / ".osp" / "roles.db").exists()


def test_machine_shutdown_needs_no_project(tmp_path):
    runtime = tmp_path / "runtime"
    root_a = tmp_path / "alpha"
    root_b = tmp_path / "beta"
    root_a.mkdir()
    root_b.mkdir()

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        client.post("/api/projects", json={"root": str(root_a)})
        client.post("/api/projects", json={"root": str(root_b)})

        response = client.post("/api/shutdown")

    assert response.status_code == 409
    assert "SHUTDOWN_UNAVAILABLE" in response.json()["detail"]


def test_deleting_the_project_db_and_sync_rebuilds_it(tmp_path):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    write_role(root, "dev", "Alpha Dev")

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        project_id = client.post("/api/projects", json={"root": str(root)}).json()["id"]
        db_path = root / ".osp" / "roles.db"
        assert db_path.is_file()

        app.state.initialized_projects.discard(project_id)
        db_path.unlink()
        assert not db_path.exists()

        report = client.post(f"/api/roles/sync?project={project_id}")
        assert report.status_code == 200, report.text
        assert db_path.is_file()
        assert [
            role["id"]
            for role in client.get(f"/api/roles?project={project_id}").json()
        ] == ["dev"]


def test_delete_unregisters_and_keeps_project_files(tmp_path):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    write_role(root, "dev", "Alpha Dev")

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        entry = client.post("/api/projects", json={"root": str(root)}).json()

        removed = client.delete(f"/api/projects/{entry['id']}")
        assert removed.status_code == 200, removed.text
        assert client.get("/api/projects").json() == []
        assert client.delete("/api/projects/ghost").status_code == 404

    assert (root / "roles" / "dev" / "role.toml").is_file()
    assert (root / ".osp" / "roles.db").is_file()


def test_project_is_not_visible_before_initial_sync_completes(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    write_role(root, "dev", "Alpha Dev")
    app = create_app(runtime_dir=runtime)
    real_sync_roles = roles.sync_roles
    sync_started = threading.Event()
    release_sync = threading.Event()
    read_finished = threading.Event()
    responses = {}

    def delayed_sync(conn, roles_dir):
        if Path(roles_dir) == root / "roles":
            sync_started.set()
            if not release_sync.wait(timeout=5):
                raise RuntimeError("timed out waiting to finish project sync")
        return real_sync_roles(conn, roles_dir)

    monkeypatch.setattr(roles, "sync_roles", delayed_sync)
    with TestClient(app) as client:
        def register():
            try:
                responses["register"] = client.post(
                    "/api/projects", json={"root": str(root)}
                )
            except Exception as exc:
                responses["register"] = exc

        def read():
            try:
                responses["read"] = client.get("/api/roles?project=alpha")
            except Exception as exc:
                responses["read"] = exc
            finally:
                read_finished.set()

        registering = threading.Thread(target=register)
        reading = threading.Thread(target=read)
        registering.start()
        assert sync_started.wait(timeout=5)
        reading.start()
        try:
            assert not read_finished.wait(timeout=0.2)
        finally:
            release_sync.set()
            registering.join(timeout=5)
            reading.join(timeout=5)

        assert not registering.is_alive()
        assert not reading.is_alive()
        assert responses["register"].status_code == 201
        assert responses["read"].status_code == 200
        assert [role["id"] for role in responses["read"].json()] == ["dev"]


def test_failed_project_initialisation_closes_connection_and_retries(
    tmp_path, monkeypatch
):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    write_role(root, "dev", "Alpha Dev")
    projects.ProjectRegistry(runtime).register(root)
    app = create_app(runtime_dir=runtime)
    real_init_db = app_module.init_db
    real_sync_roles = roles.sync_roles
    initialised = []
    should_fail = True

    def track_init(path):
        conn = real_init_db(path)
        initialised.append(conn)
        return conn

    def fail_first_sync(conn, roles_dir):
        nonlocal should_fail
        if Path(roles_dir) == root / "roles" and should_fail:
            should_fail = False
            raise RuntimeError("sync failed")
        return real_sync_roles(conn, roles_dir)

    monkeypatch.setattr(app_module, "init_db", track_init)
    monkeypatch.setattr(roles, "sync_roles", fail_first_sync)
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            failed = client.get("/api/roles?project=alpha")
            assert failed.status_code == 500
            assert len(initialised) == 1
            with pytest.raises(sqlite3.ProgrammingError, match="closed"):
                initialised[0].execute("SELECT 1")

            retried = client.get("/api/roles?project=alpha")
            assert retried.status_code == 200
            assert [role["id"] for role in retried.json()] == ["dev"]
            assert len(initialised) == 2
    finally:
        for conn in initialised:
            conn.close()


def test_concurrent_first_project_connections_initialize_once_without_leaks(
    tmp_path, monkeypatch
):
    runtime = tmp_path / "runtime"
    root = tmp_path / "alpha"
    root.mkdir()
    write_role(root, "dev", "Alpha Dev")
    projects.ProjectRegistry(runtime).register(root)
    app = create_app(runtime_dir=runtime)
    real_init_db = app_module.init_db
    initialised = []
    sync_connections = []
    initialisation_rendezvous = threading.Barrier(2)

    def track_init(path):
        conn = real_init_db(path)
        initialised.append(conn)
        return conn

    def rendezvous_sync(conn, roles_dir):
        sync_connections.append(conn)
        try:
            initialisation_rendezvous.wait(timeout=1)
        except threading.BrokenBarrierError:
            pass
        return {"added": 0, "updated": 0, "errors": [], "warnings": []}

    monkeypatch.setattr(app_module, "init_db", track_init)
    monkeypatch.setattr(roles, "sync_roles", rendezvous_sync)
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            start_together = threading.Barrier(3)
            responses = []

            def read():
                try:
                    start_together.wait(timeout=2)
                    responses.append(client.get("/api/roles?project=alpha"))
                except Exception as exc:
                    responses.append(exc)

            readers = [threading.Thread(target=read) for _ in range(2)]
            for reader in readers:
                reader.start()
            start_together.wait(timeout=2)
            for reader in readers:
                reader.join(5)

            assert not any(reader.is_alive() for reader in readers)
            assert [response.status_code for response in responses] == [200, 200]

        assert len(initialised) == 1
        assert len(sync_connections) == 1
        for conn in initialised:
            with pytest.raises(sqlite3.ProgrammingError, match="closed"):
                conn.execute("SELECT 1")
    finally:
        for conn in initialised:
            conn.close()
