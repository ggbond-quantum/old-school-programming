"""Process entry: run the role server under uvicorn."""

import os

import uvicorn

from server import config
from server.app import create_app


def main() -> None:
    runtime_dir = config.runtime_dir()
    if runtime_dir is not None:
        runtime = config.load_runtime(runtime_dir)
        port = config.serve_port(runtime, os.environ.get("OSP_ROLE_PORT"))
    else:
        port = int(os.environ.get("OSP_ROLE_PORT", str(config.DEFAULT_PORT)))
    root = os.environ.get("OSP_ROOT")
    app = create_app(root=root) if root else create_app()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port))
    app.state.uvicorn_server = server
    server.run()


if __name__ == "__main__":
    main()
