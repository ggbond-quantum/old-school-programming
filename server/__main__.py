"""Process entry: run the role server under uvicorn."""

import os

import uvicorn

from server.app import create_app


def main() -> None:
    port = int(os.environ.get("OSP_ROLE_PORT", "6677"))
    app = create_app()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port))
    app.state.uvicorn_server = server
    server.run()


if __name__ == "__main__":
    main()
