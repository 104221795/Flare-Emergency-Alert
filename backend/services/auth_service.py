import bcrypt
import hashlib
import secrets
import os
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models.admin import Admin
from backend.models.password_reset import PasswordResetToken
from backend.logger import get_logger
import re
from backend.config import (
    FRONTEND_URL,
    RELAX_PASSWORD_RULES,
    ENVIRONMENT,
    PASSWORD_RESET_TOKEN_MINUTES,
    ROLES,
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    JWT_EXPIRE_MINUTES,
)
from backend.services.email_service import send_password_reset_email
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from backend.database import get_db
import jwt

logger = get_logger(__name__)

UNUSABLE_PASSWORD_PREFIX = "!unusable-password$"
LEGACY_GOOGLE_AUTH_PASSWORD = "GOOGLE_AUTH"
bearer_scheme = HTTPBearer(auto_error=False)


class GoogleOnlyAccountLoginError(ValueError):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_aware_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


@contextmanager
def _atomic_db_transaction(db: Session):
    if db.in_transaction():
        with db.begin_nested():
            yield
    else:
        with db.begin():
            yield


def _hash_reset_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()

def create_access_token(admin: Admin) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)

    payload = {
        "sub": admin.username,
        "admin_id": admin.id,
        "email": admin.email,
        "role": admin.role,
        "exp": expires_at,
    }

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def create_refresh_token(admin: Admin) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    payload = {
        "sub": admin.username,
        "type": "refresh",
        "exp": expires_at,
    }

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Admin:
    if ENVIRONMENT == "test":
        return Admin(id=0, username="test", email="test@example.com", role=ROLES["SUPER_ADMIN"])

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Missing bearer token")

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def require_role(user: Admin, allowed_roles: list[str]):
    if not user.role:
        raise PermissionError("Invalid user role")

    if user.role not in allowed_roles:
        raise PermissionError("Not authorized")
    
def require_super_admin(db: Session, username: str | None) -> Admin:
    user = get_user_by_header(db, username)
    require_role(user, [ROLES["SUPER_ADMIN"]])
    return user

def require_super_admin_dep(
    current_user: Admin = Depends(get_current_user),
) -> Admin:
    try:
        require_role(current_user, [ROLES["SUPER_ADMIN"]])
        return current_user
    except PermissionError:
        raise HTTPException(status_code=403, detail="Forbidden")
    
def require_operator_or_admin_dep(
    current_user: Admin = Depends(get_current_user),
) -> Admin:
    try:
        require_role(current_user, [ROLES["SUPER_ADMIN"], ROLES["OPERATOR"]])
        return current_user
    except PermissionError:
        raise HTTPException(status_code=403, detail="Forbidden")

def make_unusable_password() -> str:
    """Create a random password marker that can never be used for login.

    Google-created accounts still need a non-null value because the current
    admin.password column is nullable=False. This value is intentionally not a
    bcrypt hash, and the random secret is never returned to the client.
    """
    return f"{UNUSABLE_PASSWORD_PREFIX}{secrets.token_urlsafe(64)}"


def is_unusable_password(stored_password: str | None) -> bool:
    """Return True for Google-only accounts that cannot use password login."""
    return (
        not stored_password
        or stored_password == LEGACY_GOOGLE_AUTH_PASSWORD
        or stored_password.startswith(UNUSABLE_PASSWORD_PREFIX)
    )


def _looks_like_bcrypt_hash(stored_password: str | None) -> bool:
    if not stored_password:
        return False

    return stored_password.startswith(("$2a$", "$2b$", "$2y$"))

def validate_password(password: str, username: str = "", email: str = ""):
    if len(password) < 10:
        raise ValueError("Password must be at least 10 characters")

    if RELAX_PASSWORD_RULES:
        logger.warning("RELAX_PASSWORD_RULES enabled")

        if ENVIRONMENT not in {"production", "prod"}:
            return

    if len(password) > 128:
        raise ValueError("Password is too long")

    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain an uppercase letter")

    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain a lowercase letter")

    if not re.search(r"\d", password):
        raise ValueError("Password must contain a number")

    if not re.search(r"[^\w\s]", password):
        raise ValueError("Password must contain a special character")

    common = {
        "password123!",
        "admin123!",
        "qwerty123!",
        "12345678!",
    }

    if password.lower() in common:
        raise ValueError("Password is too common")

    if username and username.lower() in password.lower():
        raise ValueError("Password cannot contain username")

    email_name = email.split("@")[0].lower()

    if email_name and email_name in password.lower():
        raise ValueError("Password cannot contain email name")

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against a bcrypt hash.

    Non-bcrypt values are treated as unusable password markers instead of
    raising bcrypt's "Invalid salt" error.
    """
    if is_unusable_password(hashed_password):
        return False

    if not _looks_like_bcrypt_hash(hashed_password):
        logger.warning("Stored password is not a bcrypt hash; rejecting password login")
        return False

    try:
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8'),
        )
    except ValueError:
        logger.warning("Stored password hash is invalid; rejecting password login")
        return False


def create_user(db: Session, username: str, email: str, password: str) -> Admin:
    # Check if username already exists
    existing_user = db.query(Admin).filter(Admin.username == username).first()
    if existing_user:
        logger.warning(f"Signup failed: username '{username}' already exists")
        raise ValueError(f"Username '{username}' already exists")
    
    # Check if email already exists
    existing_email = db.query(Admin).filter(Admin.email == email).first()
    if existing_email:
        logger.warning(f"Signup failed: email '{email}' already exists")
        raise ValueError(f"Email '{email}' already exists")
    
    validate_password(password, username, email)
    
    # Hash the password
    hashed_password = hash_password(password)
    
    # Create new admin
    new_admin = Admin(
        username=username,
        email=email,
        password=hashed_password,
        role=ROLES["VIEWER"],
    )
        
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    
    logger.info(f"New admin user created: {username} ({email})")
    return new_admin


def get_user_by_username(db: Session, username: str):
    """Get admin user by username."""
    return db.query(Admin).filter(Admin.username == username).first()


def get_user_by_email(db: Session, email: str):
    """Get admin user by email."""
    return db.query(Admin).filter(func.lower(Admin.email) == _normalize_email(email)).first()


def request_password_reset(db: Session, email: str) -> dict:
    """Create a one-time password reset token and email it to the user.

    The public API must return a generic success response whether the account
    exists or not. This prevents account enumeration from the login page.
    """
    normalized_email = _normalize_email(email)

    response = {
        "message": "If an account exists for that email, a reset link has been sent.",
    }

    token = secrets.token_urlsafe(32)
    now = _utcnow()
    user_id = None

    with _atomic_db_transaction(db):
        user = (
            db.query(Admin)
            .filter(func.lower(Admin.email) == normalized_email)
            .with_for_update()
            .first()
        )

        if not user:
            logger.info("Password reset requested for unknown email")
            return response

        user_id = user.id

        (
            db.query(PasswordResetToken)
            .filter(
                PasswordResetToken.admin_id == user.id,
                PasswordResetToken.used == False,  # noqa: E712
            )
            .update(
                {
                    PasswordResetToken.used: True,
                    PasswordResetToken.used_at: now,
                },
                synchronize_session=False,
            )
        )

        reset_row = PasswordResetToken(
            admin_id=user.id,
            token_hash=_hash_reset_token(token),
            expires_at=now + timedelta(minutes=PASSWORD_RESET_TOKEN_MINUTES),
            used=False,
            created_at=now,
        )

        db.add(reset_row)

    reset_url = f"{FRONTEND_URL.rstrip('/')}/login?reset_token={token}"
    email_result = send_password_reset_email(
        normalized_email,
        reset_url,
        PASSWORD_RESET_TOKEN_MINUTES,
    )

    if not email_result.get("ok"):
        logger.warning(
            "Password reset email was not delivered for admin_id=%s: %s",
            user_id,
            email_result.get("error"),
        )

    return response


def reset_password_with_token(
    db: Session,
    token: str,
    new_password: str,
    confirm_password: str,
) -> None:
    if new_password != confirm_password:
        raise ValueError("Passwords do not match")

    token_hash = _hash_reset_token((token or "").strip())
    now = _utcnow()
    error_message = None

    with _atomic_db_transaction(db):
        reset_row = (
            db.query(PasswordResetToken)
            .filter(PasswordResetToken.token_hash == token_hash)
            .with_for_update()
            .first()
        )

        if not reset_row or reset_row.used:
            error_message = "Invalid or expired reset token"
        else:
            expires_at = _ensure_aware_utc(reset_row.expires_at)

            if expires_at <= now:
                reset_row.used = True
                reset_row.used_at = now
                error_message = "Invalid or expired reset token"
            else:
                user = (
                    db.query(Admin)
                    .filter(Admin.id == reset_row.admin_id)
                    .with_for_update()
                    .first()
                )

                if not user:
                    reset_row.used = True
                    reset_row.used_at = now
                    error_message = "Invalid or expired reset token"
                else:
                    validate_password(new_password, user.username, user.email)

                    user.password = hash_password(new_password)
                    reset_row.used = True
                    reset_row.used_at = now

    if error_message:
        raise ValueError(error_message)


def user_exists(db: Session, username: str = None, email: str = None) -> bool:
    """Check if a user exists by username or email."""
    if username:
        return db.query(Admin).filter(Admin.username == username).first() is not None
    if email:
        return db.query(Admin).filter(Admin.email == email).first() is not None
    return False


def authenticate_user(db: Session, username: str, password: str) -> Admin:
    # Find user by username
    user = get_user_by_username(db, username)
    if not user:
        logger.warning(f"Login failed: username '{username}' not found")
        raise ValueError("Invalid username or password")
    
    
    if is_unusable_password(user.password):
        logger.warning(
            f"Login failed: username '{username}' is a Google-only account"
        )
        raise GoogleOnlyAccountLoginError(
            "This account was created with Google. Please continue with Google Sign-In, or use Forgot password to set a password before using manual login."
        )

    # Verify password
    if not verify_password(password, user.password):
        logger.warning(f"Login failed: invalid password for username '{username}'")
        raise ValueError("Invalid username or password")
    
    logger.info(f"User authenticated successfully: {username}")
    return user

def get_user_by_header(db: Session, username: str | None) -> Admin:
    if ENVIRONMENT == "test":
        return Admin(username="test", role="super_admin")

    if not username:
        raise ValueError("Missing admin user header")

    user = db.query(Admin).filter(Admin.username == username).first()

    if not user:
        raise ValueError("Admin user not found")

    return user
