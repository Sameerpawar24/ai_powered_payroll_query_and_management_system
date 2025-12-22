from src.models.user import User
from src.core.security import verify_password
from src.core.jwt import create_access_token
from sqlalchemy.orm import Session

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def authenticate_user_get_token(self, email: str, password: str):
        user = self.db.query(User).filter(User.email==email).first()
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        token = create_access_token({"user_id": user.id, "email": user.email, "role": user.role})
        return token
