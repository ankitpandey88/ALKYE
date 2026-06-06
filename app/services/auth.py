import secrets
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import jwt
from config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def generate_2fa_code() -> str:
    """Generates a random 6-digit code for 2FA."""
    # In a real app, use secrets.randbelow(1000000) and format it
    return f"{secrets.randbelow(1000000):06d}"


def hash_2fa_code(code: str) -> str:
    """Hash the 2FA code before storing it."""
    return get_password_hash(code)


def verify_2fa_code(plain_code: str, hashed_code: str) -> bool:
    """Verify a plain 2FA code against a hashed one."""
    return verify_password(plain_code, hashed_code)
