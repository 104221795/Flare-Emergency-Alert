import os
import sys
from pathlib import Path

# Keep backend imports safe in unit tests before backend.config is imported.
os.environ.setdefault("ENVIRONMENT", "test")
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ.setdefault("CORS_ALLOWED_ORIGINS", "http://localhost")
os.environ.setdefault("DISPATCH_MAX_RETRIES", "2")
os.environ.setdefault("DISPATCH_PRIORITY", "email,sms,telegram")
os.environ.setdefault("RATE_LIMIT_ENABLED", "true")
os.environ.setdefault("RATE_LIMIT_REQUESTS", "2")
os.environ.setdefault("RATE_LIMIT_WINDOW_SECONDS", "60")
os.environ["MOCK_EMAIL_DELIVERY"] = "false"
os.environ["MOCK_SMS_DELIVERY"] = "false"

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.database import init_db

# Ensure the test database schema exists before any backend tests run.
init_db()
