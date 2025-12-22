# (id, user_id, month, year, gross_salary, deductions, net_salary, bonuses, pdf_url)
from sqlalchemy import Column, Integer, String, DateTime, Text,Float,ForeignKey,LargeBinary
from datetime import datetime
from src.database.base import Base
from sqlalchemy.orm import relationship




class Payslip(Base):
    __tablename__ = "payslips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    month = Column(String, index=True)
    year = Column(Integer, index=True)
    gross_salary = Column(Float)
    deductions = Column(Float)
    net_salary = Column(Float)
    bonuses = Column(Float, default=0.0)

    pdf_url = Column(String, nullable=True)
    pdf_data = Column(LargeBinary, nullable=True)

    user = relationship("User", back_populates="payslips", lazy="joined")