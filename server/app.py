"""FastAPI application for the local role server."""

import sqlite3
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from server import board, commits, config, modules, projects, roles, runs, worklogs
from server.db import connect, init_db, resolve_db_path

VERSION = "0.2.0"
DEFAULT_ROLES_DIR = Path(__file__).resolve().parents[1] / "roles"
DEFAULT_ROOT = Path(__file__).resolve().parents[1]


class WorklogInput(BaseModel):
    role_id: str
    summary: str = Field(min_length=1)
    files: list[str] = Field(default_factory=list)
    date: str | None = None
    commit_hash: str | None = None
    run_id: int | None = None


class CommitRequestInput(BaseModel):
    role_id: str
    task: str
    message: str
    files: list[str]
    diff_summary: str = ""
    evidence: str = ""
    run_id: int | None = None


class DecisionInput(BaseModel):
    note: str = ""


class RunInput(BaseModel):
    task: str = Field(min_length=1)
    roles: list[str] = Field(min_length=1)
    server_started: bool = False


class RunCloseInput(BaseModel):
    status: str = "completed"


class BoardTaskInput(BaseModel):
    task: str
    spec: str = ""


class BoardMoveInput(BaseModel):
    status: str


class ProjectInput(BaseModel):
    root: str
    name: str | None = None


class RenameInput(BaseModel):
    new_id: str
    dry_run: bool = False


def create_app(
    db_path: Path | str | None = None,
    roles_dir: Path | str | None = None,
    root: Path | str | None = None,
    runtime_dir: Path | str | None = None,
) -> FastAPI:
    """Build the app. Startup opens the database and indexes the role packages.

    With no runtime directory the app keeps the legacy single-root mode. A
    runtime directory switches to machine mode: one registry, one connection
    per project, and every route addressed with ``?project=<id>``.
    """
    runtime_path = config.runtime_dir(runtime_dir)
    machine = runtime_path is not None
    roles_path = Path(roles_dir) if roles_dir is not None else DEFAULT_ROLES_DIR
    root_path = Path(root) if root is not None else DEFAULT_ROOT
    registry = projects.ProjectRegistry(runtime_path) if machine else None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.project_locks = {}
        app.state.project_locks_guard = threading.Lock()
        app.state.initialized_projects = set()
        if machine:
            app.state.registry = registry
            app.state.runtime_dir = runtime_path
        else:
            conn = init_db(db_path)
            app.state.db_file = resolve_db_path(db_path)
            app.state.roles_dir = roles_path
            app.state.root = root_path
            try:
                app.state.sync_report = roles.sync_roles(conn, roles_path)
            finally:
                conn.close()
        yield

    app = FastAPI(title="OSP role server", version=VERSION, lifespan=lifespan)

    @app.middleware("http")
    async def close_project_connection(request: Request, call_next):
        try:
            return await call_next(request)
        finally:
            conn = getattr(request.state, "db_conn", None)
            if conn is not None:
                conn.close()

    def project_root(request: Request) -> Path:
        """The selected project root: legacy root, or the resolved project."""
        if not machine:
            return request.app.state.root
        return request.state.project.root

    def role_dirs(root: Path) -> list[Path]:
        """Runtime roles always; the project roles when present (project wins)."""
        directories = [runtime_path / "roles"] if machine else [roles_path]
        project_roles = Path(root) / "roles"
        if machine and project_roles.is_dir() and project_roles != directories[0]:
            directories.append(project_roles)
        return directories

    def sync_project(conn: sqlite3.Connection, root: Path) -> dict:
        """Sync every role source in order and aggregate the reports."""
        aggregate = {"added": 0, "updated": 0, "errors": [], "warnings": []}
        for directory in role_dirs(root):
            if not directory.is_dir():
                continue
            report = roles.sync_roles(conn, directory)
            aggregate["added"] += report.get("added", 0)
            aggregate["updated"] += report.get("updated", 0)
            aggregate["errors"].extend(report.get("errors", []))
            aggregate["warnings"].extend(report.get("warnings", []))
        return aggregate

    def project_lock(app: FastAPI, project_id: str) -> threading.Lock:
        with app.state.project_locks_guard:
            return app.state.project_locks.setdefault(project_id, threading.Lock())

    def prepare_project(app: FastAPI, project, resync: bool = False) -> None:
        """Initialise a project once, publishing it only after a complete sync."""
        with project_lock(app, project.id):
            initialised = project.id in app.state.initialized_projects
            if initialised and not resync:
                return
            conn = connect(project.db_path) if initialised else init_db(project.db_path)
            try:
                sync_project(conn, project.root)
            finally:
                conn.close()
            app.state.initialized_projects.add(project.id)

    def project_conn(request: Request) -> sqlite3.Connection:
        """Return this request's connection, initialising its project if needed."""
        conn = getattr(request.state, "db_conn", None)
        if conn is not None:
            return conn
        if machine:
            project = request.state.project
            prepare_project(request.app, project)
            db_file = project.db_path
        else:
            db_file = request.app.state.db_file
        conn = connect(db_file)
        request.state.db_conn = conn
        return conn

    if machine:

        @app.middleware("http")
        async def resolve_project(request: Request, call_next):
            path = request.url.path
            if (
                path.startswith("/api/")
                and path not in ("/api/health", "/api/shutdown")
                and not path.startswith("/api/projects")
            ):
                try:
                    request.state.project = registry.resolve(
                        request.query_params.get("project")
                    )
                except projects.ProjectError as exc:
                    return JSONResponse(
                        status_code=exc.status_code, content={"detail": exc.detail}
                    )
            return await call_next(request)

    @app.get("/api/health")
    def health(request: Request) -> dict:
        if machine:
            return {
                "status": "ok",
                "version": VERSION,
                "mode": "machine",
                "runtime_dir": str(runtime_path),
                "projects": len(registry.list()),
                "db": str(runtime_path),
            }
        return {
            "status": "ok",
            "version": VERSION,
            "mode": "legacy",
            "runtime_dir": None,
            "projects": 1,
            "db": str(request.app.state.db_file),
        }

    @app.get("/api/projects")
    def list_projects() -> list[dict]:
        if not machine:
            return [
                {
                    "id": "default",
                    "name": root_path.name,
                    "root": str(root_path),
                    "added_at": None,
                }
            ]
        return registry.list()

    @app.post("/api/projects", status_code=201)
    def register_project(payload: ProjectInput, request: Request) -> dict:
        if not machine:
            raise HTTPException(
                status_code=409,
                detail="PROJECTS_UNAVAILABLE: start the server in machine mode",
            )
        if not Path(payload.root).is_dir():
            raise HTTPException(
                status_code=400, detail=f"BAD_ROOT: '{payload.root}' is not a directory"
            )
        entry = registry.register(payload.root, payload.name)
        project = registry.resolve(entry["id"])
        prepare_project(request.app, project, resync=True)
        return entry

    @app.delete("/api/projects/{project_id}")
    def delete_project(project_id: str, request: Request) -> dict:
        if not machine:
            raise HTTPException(
                status_code=409,
                detail="PROJECTS_UNAVAILABLE: start the server in machine mode",
            )
        if registry.get(project_id) is None:
            raise HTTPException(
                status_code=404, detail=f"unknown project '{project_id}'"
            )
        with project_lock(request.app, project_id):
            request.app.state.initialized_projects.discard(project_id)
            registry.remove(project_id)
        return {"removed": project_id}

    @app.get("/api/roles")
    def list_roles(request: Request) -> list[dict]:
        return roles.list_roles(project_conn(request))

    @app.get("/api/roles/{role_id}")
    def get_role(role_id: str, request: Request) -> dict:
        profile = roles.get_role(project_conn(request), role_id)
        if profile is None:
            raise HTTPException(status_code=404, detail=f"unknown role '{role_id}'")
        return profile

    @app.get("/api/roles/{role_id}/activation")
    def activation(role_id: str, request: Request) -> dict:
        bundle = roles.load_activation_bundle(
            project_conn(request), role_id, project_root(request)
        )
        if bundle is None:
            raise HTTPException(status_code=404, detail=f"unknown role '{role_id}'")
        return bundle

    @app.post("/api/roles/{role_id}/rename")
    def rename_role(role_id: str, payload: RenameInput, request: Request) -> dict:
        try:
            return roles.rename_role(
                project_conn(request),
                role_id,
                payload.new_id,
                project_root(request),
                payload.dry_run,
            )
        except roles.RoleRenameError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/worklogs", status_code=201)
    def create_worklog(payload: WorklogInput, request: Request) -> dict:
        log = worklogs.add_worklog(
            project_conn(request),
            project_root(request),
            payload.role_id,
            payload.summary,
            payload.files,
            payload.date,
            payload.commit_hash,
            payload.run_id,
        )
        if log is None:
            raise HTTPException(
                status_code=404, detail=f"unknown role '{payload.role_id}'"
            )
        return log

    @app.get("/api/worklogs")
    def list_worklogs(
        request: Request,
        role_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        return worklogs.list_worklogs(
            project_conn(request), role_id, limit, offset
        )

    @app.get("/api/commits/requests")
    def list_commit_requests(
        request: Request,
        status: str | None = None,
        role_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        if status is not None and status not in (
            commits.PENDING,
            commits.COMMITTED,
            commits.REJECTED,
        ):
            raise HTTPException(status_code=400, detail=f"bad request status '{status}'")
        return commits.list_requests(
            project_conn(request), status, role_id, limit, offset
        )

    @app.get("/api/commits/requests/{request_id}")
    def get_commit_request(request_id: int, request: Request) -> dict:
        item = commits.get_request(project_conn(request), request_id)
        if item is None:
            raise HTTPException(
                status_code=404, detail=f"unknown request '{request_id}'"
            )
        return item

    @app.post("/api/commits/requests", status_code=201)
    def create_commit_request(payload: CommitRequestInput, request: Request) -> dict:
        try:
            return commits.create_request(
                project_conn(request),
                project_root(request),
                payload.role_id,
                payload.task,
                payload.message,
                payload.files,
                payload.diff_summary,
                payload.evidence,
                payload.run_id,
            )
        except commits.CommitGateError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/commits/requests/{request_id}/approve")
    def approve_commit(
        request_id: int, request: Request, payload: DecisionInput | None = None
    ) -> dict:
        try:
            return commits.approve_request(
                project_conn(request),
                project_root(request),
                request_id,
                payload.note if payload else "",
            )
        except commits.CommitGateError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/commits/requests/{request_id}/reject")
    def reject_commit(request_id: int, payload: DecisionInput, request: Request) -> dict:
        try:
            return commits.reject_request(
                project_conn(request), request_id, payload.note
            )
        except commits.CommitGateError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/modules/refresh")
    def refresh_modules(request: Request) -> dict:
        return modules.refresh_modules(
            project_conn(request), project_root(request)
        )

    @app.post("/api/runs", status_code=201)
    def create_run(payload: RunInput, request: Request) -> dict:
        try:
            return runs.create_run(
                project_conn(request),
                payload.task,
                payload.roles,
                payload.server_started,
            )
        except runs.RunError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/runs")
    def list_runs(request: Request, limit: int = 50, offset: int = 0) -> list[dict]:
        return runs.list_runs(project_conn(request), limit, offset)

    @app.post("/api/runs/{run_id}/close")
    def close_run(
        run_id: int, request: Request, payload: RunCloseInput | None = None
    ) -> dict:
        try:
            return runs.close_run(
                project_conn(request),
                run_id,
                payload.status if payload else "completed",
            )
        except runs.RunError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/board")
    def get_board(request: Request) -> dict:
        return board.read_board(project_root(request))

    @app.post("/api/board/tasks", status_code=201)
    def create_board_task(payload: BoardTaskInput, request: Request) -> dict:
        try:
            return board.add_task(
                project_root(request), payload.task, payload.spec
            )
        except board.BoardError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/board/tasks/{task_id}/move")
    def move_board_task(
        task_id: str, payload: BoardMoveInput, request: Request
    ) -> dict:
        try:
            return board.move_task(
                project_root(request), task_id, payload.status
            )
        except board.BoardError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/modules")
    def get_modules(request: Request) -> dict:
        return modules.latest_snapshot(project_conn(request))

    @app.post("/api/shutdown")
    def shutdown(request: Request) -> dict:
        server = getattr(request.app.state, "uvicorn_server", None)
        if server is None:
            raise HTTPException(
                status_code=409,
                detail="SHUTDOWN_UNAVAILABLE: not running under the managed server",
            )
        server.should_exit = True
        return {"status": "stopping"}

    @app.post("/api/roles/sync")
    def sync(request: Request) -> dict:
        report = sync_project(project_conn(request), project_root(request))
        request.app.state.sync_report = report
        return report

    dist_root = runtime_path if machine else root_path
    dist = dist_root / "console" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=str(dist), html=True), name="console")

    return app


app = create_app()
