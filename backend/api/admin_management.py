from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.admin import Admin
from backend.services.auth_service import require_super_admin_dep
from backend.config import ROLES
from backend.infrastructure.audit_logger import log_event

router = APIRouter(prefix="/api/admins", tags=["admin-management"])

def format_role_label(role: str) -> str:
    if role == ROLES["SUPER_ADMIN"]:
        return "Super Admin"
    if role == ROLES["OPERATOR"]:
        return "Operator"
    if role == ROLES["VIEWER"]:
        return "Viewer"
    return role

@router.put("/{admin_id}/role")
def update_admin_role(
    admin_id: int,
    role: str,
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep),
):
    if role not in ROLES.values():
        raise HTTPException(status_code=400, detail="Invalid role")

    target = db.query(Admin).filter(Admin.id == admin_id).first()

    if not target:
        raise HTTPException(status_code=404, detail="Admin not found")

    if target.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot change your own role",
        )

    old_role = target.role

    if old_role == role:
        return {
            "ok": True,
            "role": role,
            "message": "Role unchanged",
        }

    if old_role == ROLES["SUPER_ADMIN"] and role != ROLES["SUPER_ADMIN"]:
        super_admins = (
            db.query(Admin)
            .filter(Admin.role == ROLES["SUPER_ADMIN"])
            .with_for_update()
            .all()
        )

        if len(super_admins) <= 1:
            raise HTTPException(
                status_code=400,
                detail="You cannot remove the last Super Admin",
            )

    target.role = role
    db.commit()

    log_event(
        event_type="admin_role_update",
        status="success",
        correlation_id="admin-management",
        metadata={
            "target_admin_id": target.id,
            "target_username": target.username,
            "target_email": target.email,
            "old_role": old_role,
            "new_role": role,
            "details": (
                f"Changed {target.username}'s role from "
                f"{format_role_label(old_role)} to {format_role_label(role)}"
            ),
        },
        actor=f"{current_user.username} ({format_role_label(current_user.role)})",
        admin_id=current_user.id,
    )

    return {
        "ok": True,
        "role": role,
    }

@router.get("")
def list_admins(
    db: Session = Depends(get_db),
    current_user: Admin = Depends(require_super_admin_dep),
):
    admins = db.query(Admin).all()

    return [
        {
            "id": a.id,
            "username": a.username,
            "email": a.email,
            "role": a.role,
        }
        for a in admins
    ]