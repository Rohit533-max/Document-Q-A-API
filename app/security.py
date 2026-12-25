import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi.security import HTTPBearer, OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status

from jose import jwt, JWTError
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from app.models.user import User
from app.database import get_db
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().with_name(".env"))

SECRET_KEY = os.getenv("SECRET_KEY")  # openssl rand -hex 32
if not SECRET_KEY:
    raise RuntimeError("SECRET KEY environment variable is not set.")

ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = 30

password_hash = PasswordHash.recommended()   # Argon2id

# to authenticate
oauth2_scheme = HTTPBearer()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)

def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    # creating JWT
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_MINUTES),
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


def get_current_user(
    credentials: OAuth2PasswordRequestForm = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)
    except (JWTError, ValueError):
        raise credentials_exception

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise credentials_exception

    return user
