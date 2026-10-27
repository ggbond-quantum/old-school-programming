"""Static console serving (Slice M2)."""

from fastapi.testclient import TestClient

from server.app import create_app


def test_serves_the_built_console(tmp_path):
    dist = tmp_path / "console" / "dist"
    dist.mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><body>console</body>", encoding="utf-8")
    (dist / "app.js").write_text("console.log('ok')", encoding="utf-8")
    roles = tmp_path / "roles"
    roles.mkdir()

    app = create_app(db_path=tmp_path / "roles.db", roles_dir=roles, root=tmp_path)

    with TestClient(app) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert "console" in page.text

        script = client.get("/app.js")
        assert script.status_code == 200
        assert "console.log" in script.text

        health = client.get("/api/health")
        assert health.status_code == 200
