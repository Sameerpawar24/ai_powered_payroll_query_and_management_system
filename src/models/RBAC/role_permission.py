from sqlalchemy.orm import relationship
from sqlalchemy import Column,String,Integer,Float,ForeignKey,UniqueConstraint
from src.database.base import Base



class RolePermission(Base):
    __tablename__ = "role_permissions"
    __table_args__ = (UniqueConstraint("role_id", "permission_id", name="uix_role_permission"),)

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    permission_id = Column(Integer, ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False)

    role = relationship("Role", back_populates="permissions", lazy="joined")
    permission = relationship("Permission", back_populates="roles", lazy="joined")
