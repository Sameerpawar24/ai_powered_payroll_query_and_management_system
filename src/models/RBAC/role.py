from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from src.database.base import Base

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)

    permissions = relationship("RolePermission", back_populates="role", cascade="all, delete-orphan", lazy="selectin")
    users = relationship("UserRole", back_populates="role", cascade="all, delete-orphan", lazy="selectin")
