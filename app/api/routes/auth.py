from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from database import get_db
from app.models.user import User
from app.models.auth import LoginChallenge, EmailLog
from app.services.auth import (
    verify_password,
    generate_2fa_code,
    hash_2fa_code,
    verify_2fa_code,
    create_access_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class VerifyRequest(BaseModel):
    email: EmailStr
    code: str


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    code = generate_2fa_code()
    hashed_code = hash_2fa_code(code)

    # Expires in 5 minutes
    expiry = datetime.utcnow() + timedelta(minutes=5)

    challenge = LoginChallenge(user_id=user.id, hashed_code=hashed_code, expiry=expiry)
    db.add(challenge)

    email_log = EmailLog(
        user_id=user.id,
        email_address=user.email,
        subject="Your 2FA Code",
        body=f"Your login code is: {code}. It expires in 5 minutes.",
    )
    db.add(email_log)
    db.commit()

    return {"message": "2FA code sent to email. Please verify."}


@router.post("/verify-2fa")
def verify_2fa(request: VerifyRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid request")

    # Find the latest unused challenge
    challenge = (
        db.query(LoginChallenge)
        .filter(
            LoginChallenge.user_id == user.id,
            LoginChallenge.used == False,  # noqa: E712
        )
        .order_by(LoginChallenge.id.desc())
        .first()
    )

    if not challenge:
        raise HTTPException(status_code=400, detail="No active challenge found")

    # Check expiry in Python to avoid database timezone comparison issues
    if challenge.expiry < datetime.utcnow():
        raise HTTPException(
            status_code=400, detail="No active challenge found or expired"
        )

    if not verify_2fa_code(request.code, challenge.hashed_code):
        raise HTTPException(status_code=400, detail="Invalid 2FA code")

    # Mark as used
    challenge.used = True
    db.commit()

    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role.value}
    )
    return {"access_token": access_token, "token_type": "bearer"}
