from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.infrastructure.rate_limiter import RateLimitMiddleware

from backend.api.auth import router as auth_router
from backend.api.dispatch_testing import router as dispatch_testing_router
from backend.api.history import router as history_router
from backend.api.conversations import router as conversations_router
from backend.api.orchestration import router as orchestration_router
from backend.api.history_actions import router as history_actions_router
from backend.api.monitor import router as monitor_router
from backend.api.recipients import router as recipients_router
from backend.api.admin_management import router as admin_router
from backend.api.send_sms import router as send_sms_router
from backend.api.voice import router as voice_router
from backend.config import CORS_ALLOWED_ORIGINS
from backend.database import init_db
from backend.api import sms_callback

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)


def _format_validation_errors(errors):
    formatted = []

    for error in errors:
        loc = [
            str(part)
            for part in error.get("loc", [])
            if part not in {"body", "query", "path"}
        ]
        field = ".".join(loc) or "request"

        formatted.append(
            {
                "field": field,
                "message": error.get("msg", "Invalid value"),
            }
        )

    return formatted


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = _format_validation_errors(exc.errors())

    return JSONResponse(
        status_code=400,
        content={
            "detail": {
                "code": "VALIDATION_ERROR",
                "message": "Please check the request data and try again.",
                "errors": errors,
            }
        },
    )


def health_response():
    return {
        "ok": True,
        "service": "backend",
    }


@app.get("/health", tags=["health"])
def health_check():
    return health_response()


@app.get("/api/health", tags=["health"])
def api_health_check():
    return health_response()


# Allow CORS for local development and any origins specified in environment variable
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"]
)

app.add_middleware(RateLimitMiddleware)
app.include_router(auth_router)
app.include_router(dispatch_testing_router)
app.include_router(history_router)
app.include_router(conversations_router)
app.include_router(orchestration_router)
app.include_router(history_actions_router)
app.include_router(monitor_router)
app.include_router(recipients_router)
app.include_router(admin_router)
app.include_router(sms_callback.router)
app.include_router(send_sms_router)
app.include_router(voice_router)
