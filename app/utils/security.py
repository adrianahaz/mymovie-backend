from fastapi import Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from helpers.get_db import get_db

from database import SessionLocal
from models.user import User

import hashlib
import bcrypt
from utils.jwt import decode_access_token


def get_current_user(
    authorization: str = Header(...),
    db: Session = Depends(get_db)
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )

    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)

    user_id: int = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


def _pre_hash(password: str) -> bytes:
    return hashlib.sha256(password.encode('utf-8')).digest()


def hash_password(password: str) -> str:
    prehashed = _pre_hash(password)
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(prehashed, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    prehashed = _pre_hash(plain_password)
    return bcrypt.checkpw(prehashed, hashed_password.encode('utf-8'))
