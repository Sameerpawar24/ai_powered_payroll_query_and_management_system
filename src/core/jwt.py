from datetime import datetime, timedelta
from jose import jwt
from src.core.config import settings
from typing import Dict, List, Optional


def create_access_token(
    subject: str,
    user_id: int,
    role: str,
    permissions: Optional[List[str]] = None,
    expires_delta: int = None
) -> str:

    if expires_delta is None:
        expires_delta = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    expire = datetime.utcnow() + timedelta(minutes=expires_delta)

    # Payload
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "user_id": user_id,
        "role": role,
        "permissions": permissions or []  
    }

    token = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return token


# Decode token
from jose import JWTError, jwt
def decode_token(token: str) -> Dict:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return {"error"}


# def create_access_token(data: dict, expires_delta: timedelta = None):
#     to_encode = data.copy()
#     if expires_delta:
#         expire = datetime.utcnow() + expires_delta
#     else:
#         expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
#     to_encode.update({"exp": expire})
#     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
#     return encoded_jwt

# def decode_token(token: str):
#     if not token:
#         return None
#     raw = token.split()
#     if len(raw) == 2 and raw[0].lower() == "bearer":
#         token = raw[1]
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
#         return payload
#     except Exception:
#         return None
