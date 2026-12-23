from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.middleware import SecurityHeadersAndRequestIDMiddleware


def test_security_headers_and_request_id_middleware():
    mini = FastAPI()
    mini.add_middleware(SecurityHeadersAndRequestIDMiddleware)

    @mini.get("/ping")
    def ping():
        return {"ok": True}

    client = TestClient(mini)
    r = client.get("/ping")
    assert r.status_code == 200
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["X-Request-ID"]

    r2 = client.get("/ping", headers={"X-Request-ID": "trace-123"})
    assert r2.headers["X-Request-ID"] == "trace-123"
