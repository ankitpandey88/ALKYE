from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from app.models.user import User, RoleEnum
from app.models.auth import EmailLog
from app.services.auth import get_password_hash

router = APIRouter(prefix="/dev", tags=["dev"])


@router.post("/seed/users")
def seed_users(db: Session = Depends(get_db)):
    admin = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin:
        admin = User(
            full_name="Admin User",
            email="admin@example.com",
            hashed_password=get_password_hash("Password123!"),
            role=RoleEnum.admin,
        )
        db.add(admin)

    staff = db.query(User).filter(User.email == "jamesbond@example.com").first()
    if not staff:
        staff = User(
            full_name="James Bond",
            email="jamesbond@example.com",
            hashed_password=get_password_hash("Password123!"),
            role=RoleEnum.staff,
        )
        db.add(staff)

    db.commit()
    return {"message": "Admin and James Bond seeded"}


@router.get("/email-logs/latest")
def get_latest_email_log(db: Session = Depends(get_db)):
    log = db.query(EmailLog).order_by(EmailLog.id.desc()).first()
    if not log:
        return {"message": "No email logs found"}
    return {
        "email_address": log.email_address,
        "subject": log.subject,
        "body": log.body,
        "created_at": log.created_at,
    }
