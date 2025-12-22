import os
import uuid
from sqlalchemy.orm import Session,defer
from src.models.payslip import Payslip
from src.models.user import User
from src.core.config import settings

UPLOAD_DIR = os.path.abspath("uploaded_payslips")

class PayslipService:
    def __init__(self, db: Session):
        self.db = db
        os.makedirs(UPLOAD_DIR, exist_ok=True)

    def create_payslip(self, payslip_in):
        # Legacy creation without file
        user = self.db.query(User).filter(User.id == payslip_in.user_id).first()
        if not user:
            raise ValueError("User not found")
        p = Payslip(
            user_id=payslip_in.user_id,
            month=payslip_in.month,
            year=payslip_in.year,
            gross_salary=payslip_in.gross_salary,
            deductions=payslip_in.deductions,
            net_salary=payslip_in.net_salary,
            bonuses=payslip_in.bonuses or 0.0
        )
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p

    def create_payslip_with_pdf(self, user_id: int, month: str, year: int,
                                gross_salary: float, deductions: float, net_salary: float,
                                bonuses: float, pdf_bytes: bytes, filename: str):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or user.role in ['admin','hr']:
            raise ValueError("User not found")

        ext = filename.split(".")[-1] if "." in filename else "pdf"
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(file_path, "wb") as f:
            f.write(pdf_bytes)

        p = Payslip(
            user_id=user_id,
            month=month,
            year=year,
            gross_salary=gross_salary,
            deductions=deductions,
            net_salary=net_salary,
            bonuses=bonuses,
            pdf_url=file_path,
            pdf_data=pdf_bytes
        )
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p



    def get_payslip_for_user_month(self, user_id: int, month: str, year: int):
        payslip = (
            self.db.query(
                Payslip.month,
                Payslip.gross_salary,
                Payslip.deductions,
                Payslip.net_salary,
                Payslip.bonuses,
                Payslip.pdf_url
            )
            .filter(
                Payslip.user_id == user_id,
                Payslip.month == month,
                Payslip.year == year
            )
            .first()
        )
        # payslip_id=payslip.id

        if payslip:
            # Convert SQLAlchemy Row object to dictionary
            return {"Your Payslip as follow   "
                "month":payslip.month,
                "gross_salary": payslip.gross_salary,
                "deductions": payslip.deductions,
                "net_salary": payslip.net_salary,
                "bonuses": payslip.bonuses,
                "pdf_url": payslip.pdf_url
            }

    

    def get_payslip(self, payslip_id: int):
        return self.db.query(Payslip).filter(Payslip.id == payslip_id).first()



    def payslip_id(self, user_id: int, month: str, year: int):
        res= self.db.query(Payslip.id).filter(
                Payslip.user_id == user_id,
                Payslip.month == month,
                Payslip.year == year).scalar()
        return res


    def download_payslip_pdf(self, user_id: int, month: str, year: int):
        res=self.db.query(Payslip.pdf_url).filter( Payslip.user_id == user_id,
                Payslip.month == month,
                Payslip.year == year).scalar()
        return res
            

    def delete_payslip(self, user_id: int, month: str, year: int):
        payslip = (
        self.db.query(Payslip)
        .filter(
            Payslip.user_id == user_id,
            Payslip.month == month,
            Payslip.year == year
        )
        .first()
    )
        if not payslip:
            return None
        self.db.delete(payslip)
        self.db.commit()
        self.db.flush()
        return True
    


    def get_payslip_list(self, db: Session, skip=0, limit=100):
        payslips = db.query(Payslip.id,
                Payslip.user_id,
                Payslip.month,
                Payslip.year,
                Payslip.gross_salary,
                Payslip.deductions,
                Payslip.net_salary,
                Payslip.bonuses,
                Payslip.pdf_url).offset(skip).limit(limit).all()
        
        return payslips