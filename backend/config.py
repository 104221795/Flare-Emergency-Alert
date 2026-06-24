import os
from dotenv import load_dotenv

# --- Environment Initialization ---
# Dynamically locate the repository root to ensure .env is loaded regardless of execution context
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE, ".env"))
# --- Redis / Rate Limit Backend ---
REDIS_URL = os.getenv("REDIS_URL")
RATE_LIMIT_BACKEND = os.getenv("RATE_LIMIT_BACKEND", "memory").lower()
# --- General System Settings ---
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if ENVIRONMENT == "production" and not JWT_SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY must be set in production")

if not JWT_SECRET_KEY:
    JWT_SECRET_KEY = "dev-only-change-me"

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))
DATABASE_URL = os.getenv("DATABASE_URL")

# --- AI Provider Configurations ---
# Ollama (Local LLM)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
OLLAMA_URL = os.getenv("OLLAMA_URL")

# Google Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

# Embeddings
# DEFAULT_BACKEND also controls embedding provider priority when backend="auto".
# Supported embedding providers: gemini, openai, ollama.
# Ollama embeddings are intended for local development/demo use.
OPENAI_EMBEDDING_MODEL = (
    os.getenv("OPENAI_EMBEDDING_MODEL")
    or os.getenv("EMBEDDING_MODEL")
    or "text-embedding-3-small"
)
OPENAI_EMBEDDING_DIMENSIONS = os.getenv("OPENAI_EMBEDDING_DIMENSIONS")

GEMINI_EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "gemini-embedding-001",
)
GEMINI_EMBEDDING_DIMENSIONS = os.getenv("GEMINI_EMBEDDING_DIMENSIONS")

OLLAMA_EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL")

# Logic to determine which AI service to use by default
DEFAULT_BACKEND = os.getenv("DEFAULT_BACKEND")

# --- Communication Channels ---
# Email (SendGrid)
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
FROM_EMAIL = os.getenv("FROM_EMAIL") # The verified sender address
EMAIL_NAME = os.getenv("EMAIL_NAME")   # Display name for outgoing emails
TEST_EMAIL = os.getenv("TEST_EMAIL")   # Default recipient for Dry Run/Test modes
PASSWORD_RESET_TOKEN_MINUTES = int(os.getenv("PASSWORD_RESET_TOKEN_MINUTES", "30"))

TEST_SMS_PHONE = os.getenv("TEST_SMS_PHONE")

# Telegram Bot API
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# SMS (Macrodroid Webhook)
MACRODROID_WEBHOOK_URL = os.getenv("MACRODROID_WEBHOOK_URL")
public_backend_url: str = os.getenv(
    "PUBLIC_BACKEND_URL",
    "http://localhost:8000",
)

# Demo / evaluation delivery controls
# When enabled, the backend records successful delivery results without calling the real external provider
MOCK_EMAIL_DELIVERY = os.getenv("MOCK_EMAIL_DELIVERY", "false").lower() == "true"
MOCK_SMS_DELIVERY = os.getenv("MOCK_SMS_DELIVERY", "false").lower() == "true"

# Translation
# --- Business Logic & Thresholds ---
# Supported target languages for translation engine
SUPPORTED_LANGUAGES = ["vi", "cn", "ko"]
# Min confidence score required from AI before accepting an automated translation
TRANSLATION_CONFIDENCE_THRESHOLD = 0.85

# --- Reliability & Performance (Type-casted to integers) ---
SLA_THRESHOLD = int(os.getenv("SLA_THRESHOLD", 120))    # Expected max delay in seconds
SMS_CALLBACK_TIMEOUT_SECONDS = int(
    os.getenv("SMS_CALLBACK_TIMEOUT_SECONDS", "10")
)

# --- Financial Configuration (Type-casted to floats) ---
# Used for calculating total campaign costs
EMAIL_COST_PER_MESSAGE = float(
    os.getenv("EMAIL_COST_PER_MESSAGE", "0")
)
TELEGRAM_COST_PER_BROADCAST = float(
    os.getenv("TELEGRAM_COST_PER_BROADCAST", "0")
)

# --- Feature Toggles & Routing ---
# Security bypass for development environments
RELAX_PASSWORD_RULES = os.getenv("RELAX_PASSWORD_RULES", "false").lower() == "true"

# Allowed sign-in emails and domains.
# Example: ALLOWED_LOGIN_EMAILS=admin@school.edu.vn,lead@vin.uni.edu
#          ALLOWED_LOGIN_DOMAINS=@school.edu.vn,@vin.uni.edu
ALLOWED_LOGIN_EMAILS = [
    email.strip().lower()
    for email in os.getenv("ALLOWED_LOGIN_EMAILS", "").split(",")
    if email.strip()
]
ALLOWED_LOGIN_DOMAINS = [
    domain.strip().lower()
    for domain in os.getenv(
        "ALLOWED_LOGIN_DOMAINS",
        "@school.edu.vn,@vin.uni.edu"
    ).split(",")
    if domain.strip()
]

# --- CORS Configuration ---
_raw_origins = os.getenv("CORS_ALLOWED_ORIGINS", "")

if not _raw_origins and ENVIRONMENT == "production":
    raise ValueError("CORS_ALLOWED_ORIGINS must be set in production")

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in _raw_origins.split(",")
    if origin.strip()
]

_raw_frontend_url = (os.getenv("FRONTEND_URL") or "").strip()

if ENVIRONMENT == "production" and not _raw_frontend_url:
    raise ValueError("FRONTEND_URL must be set in production")

FRONTEND_URL = (
    _raw_frontend_url.rstrip("/")
    if _raw_frontend_url
    else "http://localhost:3000"
)

DISPATCH_MAX_RETRIES = int(
    os.getenv("DISPATCH_MAX_RETRIES", "2")
)

RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
RATE_LIMIT_DEFAULT_API_REQUESTS = int(os.getenv("RATE_LIMIT_DEFAULT_API_REQUESTS", "120"))
RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS = int(
    os.getenv("RATE_LIMIT_DEFAULT_API_WINDOW_SECONDS", "60")
)
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "20"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

AI_MAX_DRAFT_DETAILS_LENGTH = int(os.getenv("AI_MAX_DRAFT_DETAILS_LENGTH", "3000"))
AI_MAX_TRANSLATION_SUBJECT_LENGTH = int(os.getenv("AI_MAX_TRANSLATION_SUBJECT_LENGTH", "240"))
AI_MAX_TRANSLATION_BODY_LENGTH = int(os.getenv("AI_MAX_TRANSLATION_BODY_LENGTH", "4000"))
AI_MAX_TRANSLATION_LANGUAGES = int(os.getenv("AI_MAX_TRANSLATION_LANGUAGES", "5"))

DISPATCH_PRIORITY = [
    platform.strip().lower()
    for platform in os.getenv(
        "DISPATCH_PRIORITY",
        "email,sms,telegram"
    ).split(",")
    if platform.strip()
]
# --- Production Guardrails ---
AI_MAX_OUTPUT_SUBJECT_LENGTH = int(os.getenv("AI_MAX_OUTPUT_SUBJECT_LENGTH", "160"))
AI_MAX_OUTPUT_BODY_LENGTH = int(os.getenv("AI_MAX_OUTPUT_BODY_LENGTH", "2500"))

DISPATCH_MAX_PLATFORMS = int(os.getenv("DISPATCH_MAX_PLATFORMS", "3"))
DISPATCH_MAX_RECIPIENTS_PER_PLATFORM = int(
    os.getenv("DISPATCH_MAX_RECIPIENTS_PER_PLATFORM", "500")
)
DISPATCH_MAX_TOTAL_RECIPIENTS = int(
    os.getenv("DISPATCH_MAX_TOTAL_RECIPIENTS", "1000")
)

DUPLICATE_SEND_PROTECTION_ENABLED = (
    os.getenv("DUPLICATE_SEND_PROTECTION_ENABLED", "true").lower() == "true"
)

RATE_LIMIT_AUTH_REQUESTS = int(os.getenv("RATE_LIMIT_AUTH_REQUESTS", "10"))
RATE_LIMIT_AUTH_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_AUTH_WINDOW_SECONDS", "60"))

RATE_LIMIT_SEND_REQUESTS = int(os.getenv("RATE_LIMIT_SEND_REQUESTS", "5"))
RATE_LIMIT_SEND_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_SEND_WINDOW_SECONDS", "300"))

RATE_LIMIT_TEST_DISPATCH_REQUESTS = int(os.getenv("RATE_LIMIT_TEST_DISPATCH_REQUESTS", "10"))
RATE_LIMIT_TEST_DISPATCH_WINDOW_SECONDS = int(
    os.getenv("RATE_LIMIT_TEST_DISPATCH_WINDOW_SECONDS", "300")
)

RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS = int(
    os.getenv("RATE_LIMIT_RECIPIENT_IMPORT_REQUESTS", "3")
)
RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS = int(
    os.getenv("RATE_LIMIT_RECIPIENT_IMPORT_WINDOW_SECONDS", "300")
)

ROLES = {
    "SUPER_ADMIN": "super_admin",
    "OPERATOR": "operator",
    "VIEWER": "viewer",
}

BOOTSTRAP_SUPER_ADMIN_USERNAME = (
    os.getenv("BOOTSTRAP_SUPER_ADMIN_USERNAME") or ""
).strip()

BOOTSTRAP_SUPER_ADMIN_EMAIL = (
    os.getenv("BOOTSTRAP_SUPER_ADMIN_EMAIL") or ""
).strip().lower()

BOOTSTRAP_SUPER_ADMIN_PASSWORD = (
    os.getenv("BOOTSTRAP_SUPER_ADMIN_PASSWORD") or ""
)
