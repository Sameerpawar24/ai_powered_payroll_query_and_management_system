from fastapi import APIRouter, Depends, HTTPException
from fastapi import status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from src.schemas.user_schema import UserCreate, UserOut
from src.schemas.auth_schema import Token, LoginIn
from src.database.session import SessionLocal
from src.service.auth_service import AuthService
from src.database.session import get_db
from src.service.user_service import create_user,get_user,get_user_by_email
from src.core.security import verify_password
from src.core.jwt import create_access_token
from src.service.rbac_service import get_permissions_for_role,get_user_direct_permissions



router = APIRouter(tags=["Auth"])


@router.post("/register")
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    try:
        user = create_user(db,user_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {
        "message": "User registered successfully",
        "user_id": user.id
    }


@router.post("/login", response_model=Token)
def login(form_data: LoginIn, db: Session = Depends(get_db)):
    user =get_user_by_email(db,form_data.email)
    if not user or not verify_password(form_data.password,user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail=" User Have Invalid credentials")

    role_permissions =get_permissions_for_role(db,user.role)  # Role-based
    user_permissions =get_user_direct_permissions(db, user.id)        # User-specific

    # Combine permissions (union)
    combined_permissions = list(set(role_permissions).union(user_permissions))


    access_token = create_access_token(
        subject=user.email,
        user_id=user.id,
        role=user.role,
        permissions=combined_permissions
    )

    # Step 4: Return token and permissions
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status_code": status.HTTP_200_OK,
            "message": "User login successfully",
            "data": {
                "access_token": access_token,
                "permissions": combined_permissions
            }
        }
    )




# @router.post("/login", response_model=Token)
# def login(form_data: LoginIn, db: Session = Depends(get_db)):
#     auth = AuthService(db)
#     token = auth.authenticate_user_get_token(form_data.email, form_data.password)
#     if not token:
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     return Token(access_token=token)
