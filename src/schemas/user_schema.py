from pydantic import BaseModel, EmailStr
from typing import Optional, List
from src.schemas.payslip_schema import PayslipOut

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    department: Optional[str] = None

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    department: Optional[str]
    payslips: List[PayslipOut] = []

    class Config:
        orm_mode = True
