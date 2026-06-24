import time
import threading
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

import jwt
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from backend.config import (
    JWT_ALGORITHM,
    JWT_SECRET_KEY,
    RATE_LIMIT_ENABLED,
    RATE_LIMIT_BACKEND,
    REDIS_URL,
    RATE_LIMIT_DEFAULT_API_REQUESTS,
    RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS,
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW_SECONDS,
    RATE_LIMIT_AUTH_REQUESTS,
    RATE_LIMIT_AUTH_WINDOW_SECONDS,
    RATE_LIMIT_SEND_REQUESTS,
    RATE_LIMIT_SEND_WINDOW_SECONDS,
    RATE_LIMIT_TEST_DISPATCH_REQUESTS,
    RATE_LIMIT_TEST_DISPATCH_WINDOW_SECONDS,
    RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS,
    RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS,
)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        max_requests: int | None = None,
        window_seconds: int | None = None,
        default_api_max_requests: int | None = None,
        default_api_window_seconds: int | None = None,
    ):
        super().__init__(app)

        # Backward compatible with old tests that instantiate:
        # RateLimitMiddleware(app, max_requests=2, window_seconds=60)
        self.default_max_requests = max_requests or RATE_LIMIT_REQUESTS
        self.default_window_seconds = window_seconds or RATE_LIMIT_WINDOW_SECONDS
        self.default_api_max_requests = (
            default_api_max_requests or RATE_LIMIT_DEFAULT_API_REQUESTS
        )
        self.default_api_window_seconds = (
            default_api_window_seconds or RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS
        )

        self.lock = threading.Lock()
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
        self.redis_client = None

        if RATE_LIMIT_BACKEND == "redis":
            if not REDIS_URL:
                raise RuntimeError(
                    "RATE_LIMIT_BACKEND=redis but REDIS_URL is not configured"
                )

            try:
                import redis

                self.redis_client = redis.Redis.from_url(
                    REDIS_URL,
                    decode_responses=True,
                )
                self.redis_client.ping()

            except Exception as exc:
                raise RuntimeError(
                    f"Redis rate limiter initialization failed: {exc}"
                ) from exc

    def _get_client_key(self, request: Request) -> str:
        auth_header = request.headers.get("authorization", "")

        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip()

            try:
                payload = jwt.decode(
                    token,
                    JWT_SECRET_KEY,
                    algorithms=[JWT_ALGORITHM],
                )

                username = payload.get("sub")

                if username:
                    return f"user:{username}"

            except Exception:
                pass

        forwarded_for = request.headers.get("x-forwarded-for")

        if forwarded_for:
            client_host = forwarded_for.split(",")[0].strip()
        else:
            client_host = request.client.host if request.client else "unknown"

        return f"ip:{client_host}"

    def _resolve_limit(self, path: str, method: str) -> Tuple[int, int] | None:
        path = path.lower()

        if method == "OPTIONS":
            return None

        if path in {"/api/health", "/health"}:
            return None

        if (
            path.startswith("/auth/login")
            or path.startswith("/auth/signup")
            or path.startswith("/auth/google")
            or path.startswith("/auth/password-reset/")
        ):
            return RATE_LIMIT_AUTH_REQUESTS, RATE_LIMIT_AUTH_WINDOW_SECONDS

        if (
            path.startswith("/api/orchestrate/send")
            or path.startswith("/api/send-sms")
            or path.startswith("/auth/send")
        ):
            return RATE_LIMIT_SEND_REQUESTS, RATE_LIMIT_SEND_WINDOW_SECONDS

        if path.startswith("/api/test/"):
            return RATE_LIMIT_TEST_DISPATCH_REQUESTS, RATE_LIMIT_TEST_DISPATCH_WINDOW_SECONDS

        if (
            path.startswith("/api/recipients/import-csv")
            or path.startswith("/auth/import")
        ):
            return (
                RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS,
                RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS,
            )

        if path.startswith("/api/orchestrate/"):
            return self.default_max_requests, self.default_window_seconds

        if path.startswith("/api/") or path == "/auth/refresh":
            return (
                self.default_api_max_requests,
                self.default_api_window_seconds,
            )

        return None

    def _build_rate_limit_detail(
        self,
        path: str,
        max_requests: int,
        window_seconds: int,
    ) -> str:
        path = path.lower()

        if path.startswith("/api/orchestrate/send") or path.startswith("/api/send-sms"):
            return (
                "Too many send requests. "
                f"Limit is {max_requests} per {window_seconds} seconds."
            )

        if path.startswith("/api/recipients/import-csv"):
            return (
                "Too many import requests. "
                f"Limit is {max_requests} per {window_seconds} seconds."
            )

        if path.startswith("/api/orchestrate/"):
            return (
                "Too many orchestration requests. "
                f"Limit is {max_requests} per {window_seconds} seconds."
            )

        return (
            "Too many requests. "
            f"Limit is {max_requests} per {window_seconds} seconds."
        )

    def _check_memory_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> bool:
        now = time.time()

        with self.lock:
            window = self.requests[key]

            while window and window[0] <= now - window_seconds:
                window.popleft()

            if len(window) >= max_requests:
                return False

            window.append(now)
            return True

    def _check_redis_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> bool:
        if not self.redis_client:
            raise RuntimeError("Redis client is not initialized")

        redis_key = f"rate_limit:{key}"

        pipe = self.redis_client.pipeline()
        pipe.incr(redis_key)
        pipe.expire(redis_key, window_seconds)
        count, _ = pipe.execute()

        return int(count) <= max_requests

    async def dispatch(self, request: Request, call_next):
        if not RATE_LIMIT_ENABLED:
            return await call_next(request)

        limit = self._resolve_limit(
            path=request.url.path,
            method=request.method.upper(),
        )

        if limit is None:
            return await call_next(request)

        max_requests, window_seconds = limit
        base_key = self._get_client_key(request)
        route_key = request.url.path.lower()
        key = f"{base_key}:{route_key}"

        if RATE_LIMIT_BACKEND == "redis":
            allowed = self._check_redis_limit(
                key=key,
                max_requests=max_requests,
                window_seconds=window_seconds,
            )
        else:
            allowed = self._check_memory_limit(
                key=key,
                max_requests=max_requests,
                window_seconds=window_seconds,
            )

        if not allowed:
            detail = self._build_rate_limit_detail(
                request.url.path,
                max_requests,
                window_seconds,
            )

            return JSONResponse(
                status_code=429,
                content={"detail": detail},
                headers={"Retry-After": str(window_seconds)},
            )

        return await call_next(request)
