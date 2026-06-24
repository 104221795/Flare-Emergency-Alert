# Backend Audit Report

Date: 2026-05-07

## Summary

The backend test suite passes after the audit fixes. I reviewed the FastAPI app wiring, authentication dependencies, rate-limited routes, dispatch integrations, and service boundaries.

## Test Results

- `.\venv\Scripts\python.exe -m pytest`: 62 passed
- `.\venv\Scripts\python.exe -m compileall -q backend`: blocked by local `__pycache__` permission errors; pytest import coverage passed

## Fixes Applied

### Protected recipient list endpoint

Bug: `GET /api/recipients` returned recipient names, emails, phone numbers, and notes without an authentication or role dependency.

Fix: Added `require_super_admin_dep` to `list_recipients`, matching the create, update, toggle, import, and cleanup endpoints.

Regression test: `test_recipient_list_requires_authenticated_super_admin`.

### Restored documented health endpoints

Bug: Documentation and rate-limiter logic referenced `/api/health`, but the FastAPI app did not expose `/health` or `/api/health`.

Fix: Added both health endpoints in `backend/api/main.py`.

Regression test: `test_documented_health_endpoints_are_available`.

### Mounted standalone SMS router

Bug: `backend/api/send_sms.py` defined `/api/send-sms`, and the rate limiter handled that path, but the router was not included in the main FastAPI app.

Fix: Included `send_sms_router` in `backend/api/main.py`.

Regression test: `test_send_sms_router_is_mounted`.

## Security Review

Confirmed:

- Auth, password reset, and Google sign-in are public by design and rate limited.
- Orchestration send, translate, approve, test dispatch, monitor, audit logs, recipient management, admin management, and SMS dispatch are role protected.
- Passwords use bcrypt, reset tokens are stored hashed, reset responses avoid account enumeration, and CSV cells are sanitized against spreadsheet formula injection.
- Production config requires `JWT_SECRET_KEY`, `CORS_ALLOWED_ORIGINS`, and `FRONTEND_URL`.

Remaining recommendations:

- Disable or restrict `/docs`, `/redoc`, and `/openapi.json` in production if this API is internet-facing.
- Use `RATE_LIMIT_BACKEND=redis` in production; in-memory limits are per-process and reset on restart.
- Add JWT revocation or refresh-token rotation if account compromise response is in scope.
- Add database-level uniqueness constraints for recipient email and phone where the target database supports it.

## Architecture Review

Strengths:

- Routes, services, models, workflow graphs, agents, and infrastructure modules are separated cleanly.
- Dispatch and pre-send workflows are isolated behind graph builders, which keeps orchestration testable.
- Guardrail validation is centralized for AI input/output and dispatch payloads.
- Role helpers provide a consistent authorization vocabulary.

Areas to improve:

- Replace manual `patch_schema()` migrations with Alembic or equivalent versioned migrations before production scale.
- Move archived code out of `backend/_archive` or exclude it from static checks; it currently interferes with broad compile checks.
- Deprecated sidecar delivery services should remain removed from deployment scope unless they are reintroduced with authentication, origin restrictions, and automated tests.

## Performance And Edge Cases

Observed protections:

- AI text lengths, translation language count, platform count, recipient count, and duplicate sends are guarded.
- Monitor endpoints cap recent logs.
- Dispatch retry behavior is covered by tests.

Recommendations:

- Paginate `/api/conversations`, `/api/recipients`, and admin lists as data grows.
- Add indexes for frequent filters and sorts, especially conversation timestamps/status and recipient contact fields.
- For high-volume dispatches, move sends to a job queue so API requests return an accepted job id instead of waiting on external providers.
- Add provider-level circuit breakers for SendGrid, Telegram, and SMS to prevent cascading latency during outages.

## Changed Files

- `backend/api/main.py`
- `backend/api/recipients.py`
- `backend/tests/test_api_routes_extra.py`
- `BACKEND_AUDIT_REPORT.md`
