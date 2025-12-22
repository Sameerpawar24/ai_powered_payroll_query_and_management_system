from pydantic import BaseModel
from typing import Optional

class PayslipCreate(BaseModel):
    user_id: int
    month: str
    year: int
    gross_salary: float
    deductions: float
    net_salary: float
    bonuses: Optional[float] = 0.0

class PayslipOut(BaseModel):
    id: int
    user_id: int
    month: str
    year: int
    gross_salary: float
    deductions: float
    net_salary: float
    bonuses: float
    pdf_url: Optional[str] = None

    class Config:
        orm_mode = True
