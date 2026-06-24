import uuid

from sqlalchemy import CHAR, create_engine, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.types import TypeDecorator

from backend.config import DATABASE_URL

# --- Safety Check ---
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured. Check your .env file.")

# --- Engine Configuration ---
engine_kwargs = {}

# SQLite specific: Allow access from multiple threads (common in web apps)
if DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

# Create the core SQLAlchemy engine
engine = create_engine(DATABASE_URL, **engine_kwargs)

# Create a session factory
# autocommit=False: Requires manual commit (safer for data integrity)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

class GUID(TypeDecorator):
    """
    Platform-independent UUID type.

    Uses PostgreSQL UUID in production and CHAR(32) for SQLite tests.
    Python values are exposed as uuid.UUID.
    """

    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))

        return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, uuid.UUID):
            uuid_value = value
        else:
            uuid_value = uuid.UUID(str(value))

        if dialect.name == "postgresql":
            return uuid_value

        return uuid_value.hex

    def process_result_value(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, uuid.UUID):
            return value

        return uuid.UUID(str(value))


# Base class for all database models to inherit from
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def register_models():
    from backend.models.admin import Admin  # noqa: F401
    from backend.models.audit_log import AuditLog  # noqa: F401
    from backend.models.conversation import Conversation  # noqa: F401
    from backend.models.message import Message  # noqa: F401
    from backend.models.recipient import Recipient  # noqa: F401
    from backend.models.password_reset import PasswordResetToken  # noqa: F401

def init_db():
    """
    Initializes the database: 
    1. Registers models 
    2. Creates missing tables 
    3. Applies manual schema updates
    4. Ensures bootstrap super admin exists
    """
    register_models()

    Base.metadata.create_all(bind=engine)

    patch_schema()

    ensure_default_super_admin()

def run_sql(conn, sql):
    """Utility to execute a raw SQL string using SQLAlchemy's text() helper."""
    conn.execute(text(sql))

def ensure_default_super_admin():
    """
    Ensure the permanent bootstrap super admin account exists.

    This function never promotes an existing non-bootstrap user. If the
    configured bootstrap username or email is already taken by a different
    account, startup fails in production instead of granting privileges.
    """

    from sqlalchemy import func

    from backend.config import (
        BOOTSTRAP_SUPER_ADMIN_EMAIL,
        BOOTSTRAP_SUPER_ADMIN_PASSWORD,
        BOOTSTRAP_SUPER_ADMIN_USERNAME,
        ENVIRONMENT,
        ROLES,
    )
    from backend.models.admin import Admin
    from backend.services.auth_service import hash_password

    missing = []

    if not BOOTSTRAP_SUPER_ADMIN_USERNAME:
        missing.append("BOOTSTRAP_SUPER_ADMIN_USERNAME")

    if not BOOTSTRAP_SUPER_ADMIN_EMAIL:
        missing.append("BOOTSTRAP_SUPER_ADMIN_EMAIL")

    if not BOOTSTRAP_SUPER_ADMIN_PASSWORD:
        missing.append("BOOTSTRAP_SUPER_ADMIN_PASSWORD")

    if missing:
        if ENVIRONMENT in {"production", "prod"}:
            raise RuntimeError(
                "Missing required bootstrap admin environment variables: "
                + ", ".join(missing)
            )

        return

    db = SessionLocal()

    try:
        user_by_username = (
            db.query(Admin)
            .filter(Admin.username == BOOTSTRAP_SUPER_ADMIN_USERNAME)
            .first()
        )

        user_by_email = (
            db.query(Admin)
            .filter(
                func.lower(Admin.email)
                == BOOTSTRAP_SUPER_ADMIN_EMAIL.lower()
            )
            .first()
        )

        if user_by_username or user_by_email:
            same_user = (
                user_by_username
                and user_by_email
                and user_by_username.id == user_by_email.id
            )

            if (
                same_user
                and user_by_username.role == ROLES["SUPER_ADMIN"]
            ):
                return

            raise RuntimeError(
                "Bootstrap super admin username/email already exists but is not "
                "a valid bootstrap super admin. Refusing to auto-promote user."
            )

        default_admin = Admin(
            username=BOOTSTRAP_SUPER_ADMIN_USERNAME,
            email=BOOTSTRAP_SUPER_ADMIN_EMAIL,
            password=hash_password(BOOTSTRAP_SUPER_ADMIN_PASSWORD),
            role=ROLES["SUPER_ADMIN"],
        )

        db.add(default_admin)
        db.commit()

    finally:
        db.close()

def patch_schema():
    """
    Manual migration handler. 
    Adds missing columns to existing tables using 'IF NOT EXISTS' 
    logic to prevent errors on subsequent runs.
    """
    with engine.connect() as conn:
        if conn.dialect.name == "sqlite":
            # SQLite does not support ALTER TABLE ADD COLUMN IF NOT EXISTS.
            # In tests, create_all already builds the schema from models.
            return

        # -------- conversations table updates --------
        # Adds metadata, UI state (pinned/highlighted), and audit timestamps
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS title VARCHAR(255)")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS is_pinned BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS is_highlighted BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS planned_for TIMESTAMP")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT NOW()")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS last_message_at TIMESTAMP")
        run_sql(conn, "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS notes TEXT")

        # -------- messages table updates --------
        # Track message status, agent attribution, and soft-delete states
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS is_pinned BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS is_highlighted BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS planned_for TIMESTAMP")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS edited_at TIMESTAMP")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT NOW()")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS agent_name VARCHAR(100)")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS agent_type VARCHAR(50)")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS status VARCHAR(30)")
        run_sql(conn, "ALTER TABLE messages ADD COLUMN IF NOT EXISTS external_id VARCHAR(100)")
        run_sql(conn, "CREATE INDEX IF NOT EXISTS ix_messages_external_id ON messages (external_id)")

        # -------- recipients table cleanup --------
        # Cleanup: Remove deprecated columns
        run_sql(conn, "ALTER TABLE recipients DROP COLUMN IF EXISTS telegram_chat_id")
        run_sql(conn, "ALTER TABLE recipients DROP COLUMN IF EXISTS role")
        run_sql(conn, "ALTER TABLE recipients DROP COLUMN IF EXISTS priority")

        # -------- admin table updates --------
        run_sql(conn, "ALTER TABLE admin ADD COLUMN IF NOT EXISTS google_sub VARCHAR(255)")

        # -------- audit_logs table updates --------
        run_sql(conn, "ALTER TABLE audit_logs ADD COLUMN IF NOT EXISTS admin_id INTEGER")
        run_sql(conn, "CREATE INDEX IF NOT EXISTS ix_audit_logs_admin_id ON audit_logs (admin_id)")
        run_sql(conn, "CREATE INDEX IF NOT EXISTS ix_audit_logs_correlation_id ON audit_logs (correlation_id)")
        run_sql(conn, "CREATE INDEX IF NOT EXISTS ix_audit_logs_event_type ON audit_logs (event_type)")
        run_sql(conn, "CREATE INDEX IF NOT EXISTS ix_audit_logs_status ON audit_logs (status)")

        run_sql(conn, """
            UPDATE audit_logs
            SET admin_id = NULL
            WHERE admin_id IS NOT NULL
            AND NOT EXISTS (
                SELECT 1 FROM admin WHERE admin.id = audit_logs.admin_id
            )
        """)

        run_sql(conn, """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1
                    FROM pg_constraint
                    WHERE conname = 'fk_audit_logs_admin_id'
                ) THEN
                    ALTER TABLE audit_logs
                    ADD CONSTRAINT fk_audit_logs_admin_id
                    FOREIGN KEY (admin_id)
                    REFERENCES admin(id)
                    ON DELETE SET NULL;
                END IF;
            END $$;
        """)

        conn.commit()
