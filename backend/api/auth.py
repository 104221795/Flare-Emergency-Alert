import os
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from fastapi import APIRouter, HTTPException, Depends, Body
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.config import (
    ALLOWED_LOGIN_DOMAINS,
    ALLOWED_LOGIN_EMAILS,
    JWT_ALGORITHM,
    JWT_SECRET_KEY,
    ROLES,
)
from backend.database import get_db
from backend.models.admin import Admin
from backend.services.auth_service import (
    create_user,
    authenticate_user,
    make_unusable_password,
    is_unusable_password,
    create_access_token,
    create_refresh_token,
    request_password_reset,
    reset_password_with_token,
    GoogleOnlyAccountLoginError,
)
from backend.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


def is_email_allowed(email: str) -> bool:
    if not email:
        return False

    normalized_email = email.strip().lower()
    if normalized_email in ALLOWED_LOGIN_EMAILS:
        return True

    for domain in ALLOWED_LOGIN_DOMAINS:
        allowed_domain = domain.strip().lower()
        if not allowed_domain:
            continue
        if not allowed_domain.startswith("@"):
            allowed_domain = f"@{allowed_domain}"
        if normalized_email.endswith(allowed_domain):
            return True

    return False


class SignupRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=10, max_length=128)
    confirm_password: str = Field(..., min_length=10, max_length=128)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=8)


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirmRequest(BaseModel):
    token: str = Field(..., min_length=20, max_length=256)
    password: str = Field(..., min_length=10, max_length=128)
    confirm_password: str = Field(..., min_length=10, max_length=128)


class SignupResponse(BaseModel):
    id: int
    username: str
    email: str
    message: str


class LoginResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    access_token: str
    refresh_token: str
    token_type: str

class LogoutResponse(BaseModel):
    message: str


class MessageResponse(BaseModel):
    message: str


@router.post("/signup", response_model=SignupResponse)
async def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """
    Register a new admin user.
    
    - **username**: Unique username (3-50 characters)
    - **email**: Valid email address
    - **password**: Password (minimum 8 characters)
    - **confirm_password**: Must match password
    """
    logger.info(f"Signup attempt for username: {request.username}")
    
    # Validate passwords match
    if request.password != request.confirm_password:
        logger.warning(f"Signup failed for {request.username}: passwords do not match")
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )

    # Enforce allowed email addresses and domains
    # Skip restriction in test environment
    if os.getenv("ENVIRONMENT") != "test":
        if not is_email_allowed(request.email):
            logger.warning(f"Signup blocked for disallowed email: {request.email}")
            raise HTTPException(
                status_code=403,
                detail="Email not authorized. Please use an approved account or domain.",
            )

    try:
        # Create the user
        new_admin = create_user(
            db=db,
            username=request.username,
            email=request.email,
            password=request.password
        )
        
        logger.info(f"Signup successful for username: {request.username}")
        
        return SignupResponse(
            id=new_admin.id,
            username=new_admin.username,
            email=new_admin.email,
            message="Signup successful! You can now login."
        )
    
    except ValueError as e:
        logger.warning(f"Signup validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error(f"Signup error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred during signup"
        )


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    logger.info(f"Login attempt for username: {request.username}")
    
    try:
        # Authenticate the user
        admin = authenticate_user(
            db=db,
            username=request.username,
            password=request.password
        )

        if not is_email_allowed(admin.email):
            logger.warning(
                f"Login blocked for disallowed email: {admin.email} (username={request.username})"
            )
            raise HTTPException(
                status_code=403,
                detail=(
                    "Account email is not authorized to login. "
                    "Please use an approved account or domain."
                ),
            )
        
        logger.info(f"Login successful for username: {request.username}")

        return {
            "id": admin.id,
            "username": admin.username,
            "email": admin.email,
            "role": admin.role,
            "access_token": create_access_token(admin),
            "refresh_token": create_refresh_token(admin),
            "token_type": "bearer",
        }
    
    except GoogleOnlyAccountLoginError as e:
        logger.warning(f"Google-only manual login rejected for {request.username}: {str(e)}")
        raise HTTPException(status_code=403, detail=str(e))

    except ValueError as e:
        logger.warning(f"Login failed for {request.username}: {str(e)}")
        raise HTTPException(status_code=401, detail=str(e))

    except HTTPException as e:
        logger.warning(
            "Login rejected for username=%s status=%s detail=%s",
            request.username,
            e.status_code,
            e.detail,
        )
        raise

    except Exception as e:
        logger.error(f"Login error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred during login"
        )


@router.post("/logout", response_model=LogoutResponse)
async def logout():
    """
    Logout user. This endpoint performs server-side cleanup if needed.
    The client should clear session state on successful logout.
    """
    logger.info("User logout endpoint called")
    
    return LogoutResponse(
        message="Logout successful! You have been signed out."
    )


@router.post("/password-reset/request", response_model=MessageResponse)
async def password_reset_request(
    request: PasswordResetRequest,
    db: Session = Depends(get_db),
):
    logger.info("Password reset requested")

    try:
        return request_password_reset(db, request.email)
    except Exception as e:
        logger.error("Password reset request error: %s", e, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred while starting password reset",
        )


@router.post("/password-reset/confirm", response_model=MessageResponse)
async def password_reset_confirm(
    request: PasswordResetConfirmRequest,
    db: Session = Depends(get_db),
):
    logger.info("Password reset confirmation submitted")

    try:
        reset_password_with_token(
            db=db,
            token=request.token,
            new_password=request.password,
            confirm_password=request.confirm_password,
        )
        return {"message": "Password reset successful. You can now login."}
    except ValueError as e:
        logger.warning("Password reset confirmation rejected: %s", e)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Password reset confirmation error: %s", e, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred while resetting password",
        )


@router.post("/google")
async def google_login(payload: dict, db: Session = Depends(get_db)):
    credential = (
        payload.get("credential")
        or payload.get("id_token")
        or payload.get("token")
    )

    if not credential:
        if payload.get("access_token"):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Google access_token is not accepted for this endpoint. "
                    "Use the ID token credential returned by the credential flow "
                    "(response.credential)."
                ),
            )
        raise HTTPException(status_code=400, detail="Missing credential")

    try:
        info = id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            os.getenv("GOOGLE_CLIENT_ID"),
        )
    except Exception as e:
        logger.warning(f"Google token verification failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid Google token")

    email = (info.get("email") or "").strip().lower()
    google_sub = info.get("sub")

    if not email or not google_sub:
        raise HTTPException(status_code=400, detail="Invalid account")

    if info.get("email_verified") is not True:
        logger.warning(f"Google login blocked for unverified email: {email}")
        raise HTTPException(status_code=403, detail="Google account email is not verified")

    if not is_email_allowed(email):
        logger.warning(f"Google login blocked for disallowed email: {email}")
        raise HTTPException(
            status_code=403,
            detail=(
                "Google account is not authorized to login. "
                "Please use an approved email address or domain."
            ),
        )

    # Check existing user after the allowlist gate.
    admin = (
        db.query(Admin)
        .filter(func.lower(Admin.email) == email)
        .first()
    )

    if admin and admin.google_sub and admin.google_sub != google_sub:
        logger.warning(
            f"Google login blocked: google_sub mismatch for email={email}"
        )
        raise HTTPException(status_code=403, detail="Google account does not match this admin")

    if not admin:
        admin = Admin(
            username=email.split("@")[0],
            email=email,
            password=make_unusable_password(),
            google_sub=google_sub,
            role="viewer",
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    else:
        changed = False

        if not admin.google_sub:
            admin.google_sub = google_sub
            changed = True

        if is_unusable_password(admin.password):
            admin.password = make_unusable_password()
            changed = True

        if changed:
            db.commit()
            db.refresh(admin)

    return {
        "id": admin.id,
        "username": admin.username,
        "email": admin.email,
        "role": admin.role,
        "access_token": create_access_token(admin),
        "refresh_token": create_refresh_token(admin),
        "token_type": "bearer",
    }

@router.post("/refresh")
def refresh_token(
    refresh_token: str = Body(...),
    db: Session = Depends(get_db),
):
    try:
        payload = jwt.decode(
            refresh_token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")

    username = payload.get("sub")

    admin = db.query(Admin).filter(Admin.username == username).first()

    if not admin:
        raise HTTPException(status_code=401, detail="User not found")

    return {
        "access_token": create_access_token(admin),
        "token_type": "bearer",
    }
