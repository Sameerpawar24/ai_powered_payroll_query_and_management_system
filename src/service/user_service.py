from src.models.user import User
from src.core.security import hash_password
from src.schemas.user_schema import UserCreate
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.utils.role_utils import RoleEnum

# class UserService:
#     def __init__(self, db: Session):
#         self.db = db

def create_user(db: Session, user_in: UserCreate):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise ValueError("User with this email already exists")
    user = User(
        name=user_in.name,
        email=user_in.email,
        password_hash=hash_password(user_in.password),
        role=RoleEnum.employee,
        department=user_in.department
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(user)
    return user



def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id==user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email==email).first()
