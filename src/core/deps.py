import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from functools import wraps

from src.database.session import get_db
from src.core.jwt import decode_token
from src.models.user import User
from src.service.rbac_service import get_effective_permissions
from pydantic import BaseModel, EmailStr

api_key_scheme = APIKeyHeader(name="Authorization")


def get_current_user(
    request:Request,
    token: str = Depends(api_key_scheme), 
    db: Session = Depends(get_db)) -> User:

    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your Token is Invalid or expired",
        )
    user_id = payload.get("user_id")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    request.state.user_id = user.id

    return user




def require_permission(permission_name: str):
    def dependency(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        # Load Hybrid RBAC permissions
        effective = get_effective_permissions(db,user_id=current_user.id,role_name=current_user.role)

        if permission_name not in effective:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied: missing permission"
            )
        return current_user
    return dependency



def require_roles(*roles):
    def _checker(current_user = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
    return _checker