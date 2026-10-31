"""Runtime and project configuration files.

``runtime.json`` holds the machine when a runtime directory exists;
``projects.json`` is the registry of project roots. Both are JSON and are
written atomically: serialise to a temporary file, then replace.
"""

import json
import logging
import os
import tempfile
from pathlib import Path

RUNTIME_FILE = "runtime.json"
REGISTRY_FILE = "projects.json"
DEFAULT_PORT = 6677

logger = logging.getLogger(__name__)


def runtime_dir(explicit: Path | str | None = None) -> Path | None:
    """Return the machine runtime directory, or ``None`` for dev mode.

    Order: the explicit argument, then ``OSP_RUNTIME_DIR``. Dev mode has no
    runtime directory and keeps the single-root behaviour.
    """
    if explicit is not None and str(explicit).strip():
        return Path(explicit)
    env = os.environ.get("OSP_RUNTIME_DIR")
    if env and env.strip():
        return Path(env)
    return None


def load_runtime(directory: Path | str) -> dict:
    """Read ``runtime.json``; a missing or unreadable file keeps the defaults."""
    data = _read_json(Path(directory) / RUNTIME_FILE)
    runtime = {"port": DEFAULT_PORT}
    if isinstance(data, dict):
        runtime.update(data)
    return runtime


def serve_port(runtime: dict | None, env_port: str | None = None) -> int:
    """Return the port to listen on: the env override, then runtime.json."""
    if env_port:
        return int(env_port)
    if isinstance(runtime, dict) and runtime.get("port") is not None:
        return int(runtime["port"])
    return DEFAULT_PORT


def save_runtime(directory: Path | str, data: dict) -> None:
    """Write ``runtime.json`` atomically."""
    _write_json(Path(directory) / RUNTIME_FILE, data)


def load_registry(directory: Path | str) -> dict:
    """Read ``projects.json``; invalid content warns and starts empty."""
    path = Path(directory) / REGISTRY_FILE
    data = _read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("projects"), list):
        return {"version": 1, "projects": []}
    version = data.get("version", 1)
    return {"version": version, "projects": data["projects"]}


def save_registry(directory: Path | str, data: dict) -> None:
    """Write ``projects.json`` atomically."""
    _write_json(Path(directory) / REGISTRY_FILE, data)


def _read_json(path: Path):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("%s is unreadable (%s); using defaults", path, exc)
        return None


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=f"{path.name}.tmp-", dir=path.parent
    )
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()
