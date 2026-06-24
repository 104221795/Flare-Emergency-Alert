from sqlalchemy.orm import Session
from backend.models.admin import Admin


def get_admin_by_username(db: Session, username: str):
    if not username:
        return None

    return db.query(Admin).filter(Admin.username == username).first()