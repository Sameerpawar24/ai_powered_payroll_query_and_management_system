from src.database.base import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship
from datetime import datetime
from src.utils.role_utils import RoleEnum
from sqlalchemy import Enum



class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="employee")
    department = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    payslips = relationship("Payslip", back_populates="user", cascade="all, delete-orphan", lazy="selectin")
    logs = relationship("Log", back_populates="user", cascade="all, delete-orphan", lazy="selectin")

    roles = relationship("UserRole", back_populates="user", cascade="all, delete-orphan", lazy="selectin")
    permissions = relationship("UserPermission", back_populates="user", cascade="all, delete-orphan", lazy="selectin")    # user_permissions = relationship("User_Permission", back_populates="users", cascade="all, delete-orphan")


