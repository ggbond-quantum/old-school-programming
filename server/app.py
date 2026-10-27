"""FastAPI application for the local role server."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from server import board, commits, modules, roles, runs, worklogs
from server.db import init_db, resolve_db_path

VERSION = "0.1.0"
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


def create_app(
    db_path: Path | str | None = None,
    roles_dir: Path | str | None = None,
    root: Path | str | None = None,
) -> FastAPI:
    """Build the app. Startup opens the database and indexes the role packages."""
    roles_path = Path(roles_dir) if roles_dir is not None else DEFAULT_ROLES_DIR
    root_path = Path(root) if root is not None else DEFAULT_ROOT

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        conn = init_db(db_path)
        app.state.conn = conn
        app.state.db_file = resolve_db_path(db_path)
        app.state.roles_dir = roles_path
        app.state.root = root_path
        app.state.sync_report = roles.sync_roles(conn, roles_path)
        yield
        conn.close()

    app = FastAPI(title="OSP role server", version=VERSION, lifespan=lifespan)

    @app.get("/api/health")
    def health(request: Request) -> dict:
        return {
            "status": "ok",
            "version": VERSION,
            "db": str(request.app.state.db_file),
        }

    @app.get("/api/roles")
    def list_roles(request: Request) -> list[dict]:
        return roles.list_roles(request.app.state.conn)

    @app.get("/api/roles/{role_id}")
    def get_role(role_id: str, request: Request) -> dict:
        profile = roles.get_role(request.app.state.conn, role_id)
        if profile is None:
            raise HTTPException(status_code=404, detail=f"unknown role '{role_id}'")
        return profile

    @app.get("/api/roles/{role_id}/activation")
    def activation(role_id: str, request: Request) -> dict:
        bundle = roles.load_activation_bundle(
            request.app.state.conn, role_id, request.app.state.root
        )
        if bundle is None:
            raise HTTPException(status_code=404, detail=f"unknown role '{role_id}'")
        return bundle

    @app.post("/api/worklogs", status_code=201)
    def create_worklog(payload: WorklogInput, request: Request) -> dict:
        log = worklogs.add_worklog(
            request.app.state.conn,
            request.app.state.root,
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
            request.app.state.conn, role_id, limit, offset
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
            request.app.state.conn, status, role_id, limit, offset
        )

    @app.get("/api/commits/requests/{request_id}")
    def get_commit_request(request_id: int, request: Request) -> dict:
        item = commits.get_request(request.app.state.conn, request_id)
        if item is None:
            raise HTTPException(
                status_code=404, detail=f"unknown request '{request_id}'"
            )
        return item

    @app.post("/api/commits/requests", status_code=201)
    def create_commit_request(payload: CommitRequestInput, request: Request) -> dict:
        try:
            return commits.create_request(
                request.app.state.conn,
                request.app.state.root,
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
                request.app.state.conn,
                request.app.state.root,
                request_id,
                payload.note if payload else "",
            )
        except commits.CommitGateError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/commits/requests/{request_id}/reject")
    def reject_commit(request_id: int, payload: DecisionInput, request: Request) -> dict:
        try:
            return commits.reject_request(
                request.app.state.conn, request_id, payload.note
            )
        except commits.CommitGateError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/modules/refresh")
    def refresh_modules(request: Request) -> dict:
        return modules.refresh_modules(
            request.app.state.conn, request.app.state.root
        )

    @app.post("/api/runs", status_code=201)
    def create_run(payload: RunInput, request: Request) -> dict:
        try:
            return runs.create_run(
                request.app.state.conn,
                payload.task,
                payload.roles,
                payload.server_started,
            )
        except runs.RunError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/runs")
    def list_runs(request: Request, limit: int = 50, offset: int = 0) -> list[dict]:
        return runs.list_runs(request.app.state.conn, limit, offset)

    @app.post("/api/runs/{run_id}/close")
    def close_run(
        run_id: int, request: Request, payload: RunCloseInput | None = None
    ) -> dict:
        try:
            return runs.close_run(
                request.app.state.conn,
                run_id,
                payload.status if payload else "completed",
            )
        except runs.RunError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/board")
    def get_board(request: Request) -> dict:
        return board.read_board(request.app.state.root)

    @app.post("/api/board/tasks", status_code=201)
    def create_board_task(payload: BoardTaskInput, request: Request) -> dict:
        try:
            return board.add_task(
                request.app.state.root, payload.task, payload.spec
            )
        except board.BoardError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.post("/api/board/tasks/{task_id}/move")
    def move_board_task(
        task_id: str, payload: BoardMoveInput, request: Request
    ) -> dict:
        try:
            return board.move_task(
                request.app.state.root, task_id, payload.status
            )
        except board.BoardError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail)

    @app.get("/api/modules")
    def get_modules(request: Request) -> dict:
        return modules.latest_snapshot(request.app.state.conn)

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
        report = roles.sync_roles(request.app.state.conn, request.app.state.roles_dir)
        request.app.state.sync_report = report
        return report

    dist = root_path / "console" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=str(dist), html=True), name="console")

    return app


app = create_app()
