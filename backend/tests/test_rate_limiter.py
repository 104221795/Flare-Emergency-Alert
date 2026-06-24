from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.config import (
    RATE_LIMIT_AUTH_REQUESTS,
    RATE_LIMIT_AUTH_WINDOW_SECONDS,
    RATE_LIMIT_DEFAULT_API_REQUESTS,
    RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS,
    RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS,
    RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS,
    RATE_LIMIT_SEND_REQUESTS,
    RATE_LIMIT_SEND_WINDOW_SECONDS,
)
from backend.infrastructure.rate_limiter import RateLimitMiddleware


def test_rate_limit_blocks_after_max_requests():
    app = FastAPI()

    @app.get("/api/orchestrate/test")
    def test_endpoint():
        return {"ok": True}

    app.add_middleware(RateLimitMiddleware, max_requests=2, window_seconds=60)
    client = TestClient(app, raise_server_exceptions=False)

    assert client.get("/api/orchestrate/test").status_code == 200
    assert client.get("/api/orchestrate/test").status_code == 200
    response = client.get("/api/orchestrate/test")
    assert response.status_code == 429
    assert "Too many orchestration requests" in response.json()["detail"]


def test_rate_limit_not_applied_to_other_paths():
    app = FastAPI()

    @app.get("/api/health")
    def health_check():
        return {"ok": True}

    app.add_middleware(RateLimitMiddleware, max_requests=1, window_seconds=60)
    client = TestClient(app)

    for _ in range(3):
        assert client.get("/api/health").status_code == 200


def test_default_api_rate_limit_applies_to_api_paths():
    app = FastAPI()

    @app.get("/api/conversations")
    def conversations():
        return {"ok": True}

    app.add_middleware(
        RateLimitMiddleware,
        default_api_max_requests=2,
        default_api_window_seconds=60,
    )
    client = TestClient(app, raise_server_exceptions=False)

    assert client.get("/api/conversations").status_code == 200
    assert client.get("/api/conversations").status_code == 200
    response = client.get("/api/conversations")

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert response.json()["detail"] == (
        "Too many requests. Limit is 2 per 60 seconds."
    )


def test_auth_refresh_uses_default_api_rate_limit():
    middleware = RateLimitMiddleware(FastAPI())

    assert middleware._resolve_limit(
        "/auth/refresh",
        "POST",
    ) == (
        RATE_LIMIT_DEFAULT_API_REQUESTS,
        RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS,
    )


def test_password_reset_routes_use_auth_rate_limit():
    middleware = RateLimitMiddleware(FastAPI())

    assert middleware._resolve_limit(
        "/auth/password-reset/request",
        "POST",
    ) == (RATE_LIMIT_AUTH_REQUESTS, RATE_LIMIT_AUTH_WINDOW_SECONDS)


def test_specific_send_and_import_limits_win_over_default_api_limit():
    middleware = RateLimitMiddleware(FastAPI())

    assert middleware._resolve_limit(
        "/api/orchestrate/send",
        "POST",
    ) == (RATE_LIMIT_SEND_REQUESTS, RATE_LIMIT_SEND_WINDOW_SECONDS)

    assert middleware._resolve_limit(
        "/api/send-sms",
        "POST",
    ) == (RATE_LIMIT_SEND_REQUESTS, RATE_LIMIT_SEND_WINDOW_SECONDS)

    assert middleware._resolve_limit(
        "/api/recipients/import-csv",
        "POST",
    ) == (
        RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS,
        RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS,
    )


def test_import_rate_limit_message_is_specific():
    app = FastAPI()

    @app.post("/api/recipients/import-csv")
    def import_csv():
        return {"ok": True}

    app.add_middleware(RateLimitMiddleware)
    client = TestClient(app, raise_server_exceptions=False)

    for _ in range(RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS):
        assert client.post("/api/recipients/import-csv").status_code == 200

    response = client.post("/api/recipients/import-csv")

    assert response.status_code == 429
    assert response.headers["Retry-After"] == str(
        RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS
    )
    assert response.json()["detail"].startswith("Too many import requests.")
