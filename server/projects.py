"""Project registry: ids, roots, per-project paths, and resolution rules.

The registry lives in ``projects.json`` inside the machine runtime. Project
ids are directory-name slugs with ``-2``/``-3`` suffixes on collision; nothing
is hashed. A project keeps its own database and roles under its root.
"""

import os
import re
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from server import config

if os.name == "nt":
    import msvcrt
else:
    import fcntl


class ProjectError(Exception):
    """A refusal the caller must show, with the HTTP status it maps to."""

    def __init__(self, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def slugify(name: str) -> str:
    """Lowercase ASCII slug with hyphen separators; empty becomes ``project``."""
    text = re.sub(r"[^a-z0-9]+", "-", str(name).lower())
    text = text.strip("-")
    return text or "project"


@dataclass
class Project:
    """One registered project root."""

    id: str
    name: str
    root: Path

    @property
    def roles_dir(self) -> Path:
        return self.root / "roles"

    @property
    def db_path(self) -> Path:
        return self.root / ".osp" / "roles.db"


@contextmanager
def _registry_lock(runtime_dir: Path):
    """Serialize registry mutations across threads and processes."""
    runtime_dir.mkdir(parents=True, exist_ok=True)
    with (runtime_dir / "projects.lock").open("a+b") as lock:
        lock.seek(0, os.SEEK_END)
        if lock.tell() == 0:
            lock.write(b"\0")
            lock.flush()
        lock.seek(0)
        if os.name == "nt":
            while True:
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    time.sleep(0.05)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


class ProjectRegistry:
    """Read and write the machine registry and resolve a request's project."""

    def __init__(self, runtime_dir: Path | str):
        self.runtime_dir = Path(runtime_dir)

    def list(self) -> list[dict]:
        """Return registry entries, flagging a root that no longer exists."""
        entries = []
        for entry in config.load_registry(self.runtime_dir)["projects"]:
            item = dict(entry)
            if not Path(item["root"]).is_dir():
                item["missing"] = True
            entries.append(item)
        return entries

    def get(self, project_id: str) -> dict | None:
        """Return one registry entry, or ``None``."""
        for entry in self.list():
            if entry["id"] == project_id:
                return entry
        return None

    def register(self, root: Path | str, name: str | None = None) -> dict:
        """Add a project root; a duplicate root returns its existing entry."""
        root_path = Path(root).expanduser().resolve()
        with _registry_lock(self.runtime_dir):
            data = config.load_registry(self.runtime_dir)
            for entry in data["projects"]:
                if Path(entry["root"]).resolve() == root_path:
                    return dict(entry)

            base = slugify(root_path.name)
            taken = {entry["id"] for entry in data["projects"]}
            project_id = base
            suffix = 2
            while project_id in taken:
                project_id = f"{base}-{suffix}"
                suffix += 1

            entry = {
                "id": project_id,
                "name": name or root_path.name,
                "root": str(root_path),
                "added_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            }
            data["projects"].append(entry)
            config.save_registry(self.runtime_dir, data)
            return dict(entry)

    def remove(self, project_id: str) -> bool:
        """Unregister a project. Project files are never touched."""
        with _registry_lock(self.runtime_dir):
            data = config.load_registry(self.runtime_dir)
            kept = [entry for entry in data["projects"] if entry["id"] != project_id]
            if len(kept) == len(data["projects"]):
                return False
            data["projects"] = kept
            config.save_registry(self.runtime_dir, data)
            return True

    def resolve(self, requested: str | None = None) -> Project:
        """Resolve the project a request addresses.

        Order: the requested id, ``OSP_PROJECT``, the sole registered project.
        An unknown id is 404; a missing root is 409; an ambiguous or empty
        registry is 400.
        """
        project_id = requested or os.environ.get("OSP_PROJECT")
        if project_id:
            entry = self.get(project_id)
            if entry is None:
                raise ProjectError(f"PROJECT_UNKNOWN: no project '{project_id}'", 404)
            return self._project(entry)

        entries = self.list()
        if not entries:
            raise ProjectError(
                "PROJECT_REQUIRED: register a project or pass ?project=<id>", 400
            )
        if len(entries) > 1:
            raise ProjectError(
                "PROJECT_REQUIRED: more than one project is registered; "
                "pass ?project=<id>",
                400,
            )
        return self._project(entries[0])

    @staticmethod
    def _project(entry: dict) -> Project:
        root = Path(entry["root"])
        if not root.is_dir():
            raise ProjectError(
                f"PROJECT_MISSING: project '{entry['id']}' root is not a directory: "
                f"'{root}'",
                409,
            )
        return Project(id=entry["id"], name=entry["name"], root=root)
