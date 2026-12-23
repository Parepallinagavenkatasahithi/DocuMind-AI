from fastapi.testclient import TestClient

from app.main import app


def test_global_exception_handlers_return_clean_json():
    @app.get("/_test_boom")
    def _boom():
        raise RuntimeError("secret db password leak")

    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/_test_boom")
    assert r.status_code == 500
    assert r.json() == {"detail": "Internal server error.", "status_code": 500}
    assert "secret" not in r.text
