from sqlalchemy import Column, Integer, String, DateTime, Text,Float,ForeignKey
from datetime import datetime
from src.database.base import Base
from sqlalchemy.orm import relationship

#(id, title, content, updated_at)


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow)


