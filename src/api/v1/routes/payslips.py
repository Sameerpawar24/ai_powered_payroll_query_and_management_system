from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from fastapi import status
from fastapi.responses import FileResponse
from src.database.session import get_db
from src.service.payslips_service import PayslipService
from src.service.vectordb_service import delete_payslips_by_ids
from src.ai.rag_pipeline import RAGPipeline
from src.utils.month_utils import MonthEnum
from src.core.deps import get_current_user, require_permission,require_roles
from src.schemas.chat_schema import QueryIn
from src.models.payslip import Payslip
# from src.service.vectordb_service import delete_payslip_vectors
from src.models.user import User
from src.ai.prompt import prompt
from langchain_groq import ChatGroq

router = APIRouter(prefix="/payslips",tags=["Payslips"])


# ------------------------- Upload Payslip -------------------------
@router.post("/upload_payslips", status_code=status.HTTP_201_CREATED,dependencies=[Depends(require_roles("admin",'hr'))])
async def upload_payslip(
    user_id: int = Form(...),
    month: MonthEnum = Form(...),
    year: int = Form(...,gt=2023),
    gross_salary: float = Form(...,gt=1),
    deductions: float = Form(...),
    net_salary: float = Form(...,gt=1),
    bonuses: float = Form(0.0),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    

    # Check if a payslip already exists
    existing_payslip = db.query(Payslip).filter_by(
        user_id=user_id, month=month, year=year
    ).first()

    if existing_payslip:
        raise HTTPException(
            status_code=400,
            detail=f"Payslip for user {user_id} for Given Month and Year is already exists."
        )

    pdf_bytes = await file.read()
    svc = PayslipService(db)
    rag = RAGPipeline()

    try:
        payslip = svc.create_payslip_with_pdf(
            user_id=user_id,
            month=month,
            year=year,
            gross_salary=gross_salary,
            deductions=deductions,
            net_salary=net_salary,
            bonuses=bonuses,
            pdf_bytes=pdf_bytes,
            filename=file.filename,
        )

        rag.index_pdf(
        pdf_path=payslip.pdf_url,
        metadata={
        "doc_id": f"payslip-{payslip.id}",
        "user_id": payslip.user_id,
        "type": "payslip",
        "month": month.value,
        "year": payslip.year,
    },
)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process payslip: {str(e)}"
        )

    return {
        "success": True,
        "message": "Payslip uploaded and indexed successfully",
        "data": {
            "payslip_id": payslip.id,
            "pdf_url": payslip.pdf_url
        },
        "error": None
    }




@router.get("/get_payslip/{user_id}/{month}/{year}", status_code=status.HTTP_200_OK,dependencies=[Depends(require_roles("admin",'hr'))])
def get_payslips(
    user_id: int,
    month: MonthEnum,
    year: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)

):
    svc = PayslipService(db)

    if user_id == current_user.id or current_user.role in ["hr", "admin"]:
        res = svc.get_payslip_for_user_month(user_id=user_id, month=month.value, year=year)
        if not res:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payslip not found"
            )
        return {
            "success": True,
            "message": "Payslip retrieved successfully",
            "data": res,
            "error": None
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this payslip"
        )

# ------------------------- Delete Payslip -------------------------
@router.delete(
    "/delete_payslips/{user_id}/{month}/{year}",
    dependencies=[Depends(require_roles("admin", "hr"))]
)
def delete_payslips(
    user_id: int,
    month: MonthEnum,
    year: int,
    db: Session = Depends(get_db)
):
    svc = PayslipService(db)
    p_id=svc.payslip_id(user_id=user_id,month=month.value,year=year)
    d_vdb=delete_payslips_by_ids(payslip_id=p_id)
    if not d_vdb:
        raise HTTPException(
            status_code=404,
            detail="Payslip not deleted in vector db"
        )
   
    payslip = svc.delete_payslip(
        user_id=user_id,
        month=month.value,
        year=year,
    )
    if not payslip:
        raise HTTPException(
            status_code=404,
            detail="Payslip not found"
        )
    
    return {
        "success": True,
        "message": "Payslip deleted successfully"
    }



# @router.post('/get_id')
# def get_pay_id(user_id: int,month: MonthEnum,year: int,db: Session = Depends(get_db)):
#     svc=PayslipService(db)
#     p_id=svc.payslip_id(user_id=user_id,month=month.value,year=year)
#     return p_id



@router.get("/download_payslips", response_class=FileResponse)
def download_payslips(
    user_id: int,
    month: MonthEnum,
    year: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    

    user = db.query(User).filter(User.id == user_id).first()
    if current_user.id != user_id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view this payslip"
        )

    svc = PayslipService(db)
    file_path = svc.download_payslip_pdf(user_id, month.value, year)

    if not file_path:
        raise HTTPException(
            status_code=404,
            detail="Payslip not found"
        )
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )


    

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"{user_id}_{month.value}_{year}_payslip.pdf"
    )


@router.get('/get_list/payslip',dependencies=[Depends(require_roles("admin",'hr'))])
def get_payslip(db: Session = Depends(get_db),skip=0,limit=100):
    svc = PayslipService(db)
    return svc.get_payslip_list(db=db,skip=skip,limit=limit)


@router.get("/get_vstore")
def getvstore():
    svc=RAGPipeline()
    return svc.vectorstore.get()

























#------------------------------------------------------------
    # payslip = svc.payslip_id(
    #     user_id=user_id,
    #     month=month.value,
    #     year=year
    # )

    # if not payslip:
    #     raise HTTPException(status_code=404, detail="Payslip not found")
    
    # v_d=delete_payslip_vectors(payslip)
    # d_d=svc.delete_payslip(user_id, month.value, year)
    

    # if v_d and d_d:
    #     return {
    #         "success": True,
    #         "message": "Payslip deleted successfully"
    #     }
    
    # else:
    #     return {
    #         'success':False,
    #         'messege':"internal error"
    #     }
#--------------------------------------------------------------







# @router.delete("/delete_payslips/{user_id}/{month}/{year}", status_code=status.HTTP_200_OK,dependencies=[Depends(require_roles("admin",'hr'))])
# def delete_payslips(
#     user_id: int,
#     month: MonthEnum,
#     year: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     # if current_user.role.lower() != "hr":
#     #     raise HTTPException(
#     #         status_code=status.HTTP_403_FORBIDDEN,
#     #         detail="You don't have permission to delete payslips"
#     #     )

#     svc = PayslipService(db)
#     vb=delete_payslips_by_ids(user_id=user_id, month=month.name, year=year)

#     deleted = svc.delete_payslip(user_id=user_id, month=month.name, year=year)
#     # Remove from vector DB

#     if not deleted and not vb:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Payslip not found"
#         )

#     return {
#         "success": True,
#         "message": "Payslip deleted successfully",
#         "data": {"user_id": user_id, "month": month, "year": year},
#         "error": None
#     }

                    



# @router.post("/upload",dependencies=[Depends(require_permission("payslips.upload"))])
# async def upload_payslip(
#     user_id: int = Form(...),
#     month: str = Form(...),
#     year: int = Form(...),
#     gross_salary: float = Form(...),
#     deductions: float = Form(...),
#     net_salary: float = Form(...),
#     bonuses: float = Form(0.0),
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user = Depends(get_current_user)):

#     pdf_bytes = await file.read()
#     svc = PayslipService(db)
#     try:
#         payslip = svc.create_payslip_with_pdf(
#             user_id=user_id,
#             month=month,
#             year=year,
#             gross_salary=gross_salary,
#             deductions=deductions,
#             net_salary=net_salary,
#             bonuses=bonuses,
#             pdf_bytes=pdf_bytes,
#             filename=file.filename
#         )
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))

#     return {"message": "Payslip uploaded", "payslip_id": payslip.id, "pdf_url": payslip.pdf_url}









# from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
# from sqlalchemy.orm import Session
# from fastapi import status
# from src.database.session import get_db
# from src.service.payslips_service import PayslipService
# from src.service.vectordb_service import delete_payslips_by_ids, delete_payslip_vectors
# from src.ai.rag_pipeline import RAGPipeline
# from src.utils.month_utils import MonthEnum
# from src.core.deps import get_current_user
# from src.models.payslip import Payslip
# from src.models.user import User

# router = APIRouter(tags=["Payslips"])

# # ------------------------- Upload Payslip -------------------------
# @router.post("/upload_payslips", status_code=status.HTTP_201_CREATED)
# async def upload_payslip(
#     user_id: int = Form(...),
#     month: MonthEnum = Form(...),
#     year: int = Form(...),
#     gross_salary: float = Form(...),
#     deductions: float = Form(...),
#     net_salary: float = Form(...),
#     bonuses: float = Form(0.0),
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     if not file.filename.lower().endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Only PDF files are allowed")

#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"User with id {user_id} not found"
#         )

#     existing_payslip = db.query(Payslip).filter_by(
#         user_id=user_id, month=month, year=year
#     ).first()

#     if existing_payslip:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Payslip for user {user_id} for the given month and year already exists."
#         )

#     pdf_bytes = await file.read()
#     svc = PayslipService(db)
#     rag = RAGPipeline()

#     try:
#         payslip = svc.create_payslip_with_pdf(
#             user_id=user_id,
#             month=month,
#             year=year,
#             gross_salary=gross_salary,
#             deductions=deductions,
#             net_salary=net_salary,
#             bonuses=bonuses,
#             pdf_bytes=pdf_bytes,
#             filename=file.filename,
#         )

#         # Index in Qdrant with payload
#         rag.index_pdf(
#             pdf_path=payslip.pdf_url,
#             metadata={
#                 "doc_id": f"payslip-{payslip.id}",
#                 "user_id": payslip.user_id,
#                 "type": "payslip",
#                 "month": month.value,
#                 "year": payslip.year,
#                 "text": payslip.pdf_url  # Store text content or PDF URL
#             }
#         )

#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=f"Failed to process payslip: {str(e)}"
#         )

#     return {
#         "success": True,
#         "message": "Payslip uploaded and indexed successfully",
#         "data": {"payslip_id": payslip.id, "pdf_url": payslip.pdf_url},
#         "error": None
#     }


# # ------------------------- Get Payslip -------------------------
# @router.get("/get_payslip/{user_id}/{month}/{year}", status_code=status.HTTP_200_OK)
# def get_payslips(
#     user_id: int,
#     month: str,
#     year: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     svc = PayslipService(db)

#     if user_id == current_user.id or current_user.role in ["hr", "admin"]:
#         res = svc.get_payslip_for_user_month(user_id=user_id, month=month, year=year)
#         if not res:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payslip not found")
#         return {"success": True, "message": "Payslip retrieved successfully", "data": res, "error": None}
#     else:
#         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to view this payslip")


# # ------------------------- Delete Payslip -------------------------
# @router.delete("/delete_payslips/{user_id}/{month}/{year}")
# def delete_payslips(
#     user_id: int,
#     month: MonthEnum,
#     year: int,
#     db: Session = Depends(get_db)
# ):
#     svc = PayslipService(db)
#     rag = RAGPipeline()

#     payslip = svc.payslip_id(user_id=user_id, month=month.value, year=year)
#     if not payslip:
#         raise HTTPException(status_code=404, detail="Payslip not found")

#     # Delete from Qdrant (permanent)
#     delete_payslip_vectors(payslip)

#     # Delete from DB
#     deleted = svc.delete_payslip(user_id=user_id, month=month.value, year=year)

#     if deleted:
#         return {"success": True, "message": "Payslip deleted successfully"}
#     else:
#         return {"success": False, "message": "Internal error"}


# #---------------------------------------------------------------------------------------------------------
# # from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
# # from sqlalchemy.orm import Session
# # from fastapi import status
# # from src.database.session import get_db
# # from src.service.payslips_service import PayslipService
# # from src.service.vectordb_service import delete_payslips_by_ids
# # from src.ai.rag_pipeline import RAGPipeline
# # from src.utils.month_utils import MonthEnum
# # from src.core.deps import get_current_user, require_permission,require_roles
# # from src.schemas.chat_schema import QueryIn
# # from src.models.payslip import Payslip
# # from src.service.vectordb_service import delete_payslip_vectors
# # from src.models.user import User
# # from src.ai.prompt import prompt
# # from langchain_groq import ChatGroq

# # router = APIRouter(tags=["Payslips"])


# # # ------------------------- Upload Payslip -------------------------
# # @router.post("/upload_payslips", status_code=status.HTTP_201_CREATED)#,dependencies=[Depends(require_roles("admin",'hr'))])
# # async def upload_payslip(
# #     user_id: int = Form(...),
# #     month: MonthEnum = Form(...),
# #     year: int = Form(...),
# #     gross_salary: float = Form(...),
# #     deductions: float = Form(...),
# #     net_salary: float = Form(...),
# #     bonuses: float = Form(0.0),
# #     file: UploadFile = File(...),
# #     db: Session = Depends(get_db),
# #     current_user=Depends(get_current_user),
# # ):
# #     if not file.filename.lower().endswith(".pdf"):
# #         raise HTTPException(status_code=400, detail="Only PDF files are allowed")

# #     user = db.query(User).filter(User.id == user_id).first()
# #     if not user:
# #         raise HTTPException(
# #             status_code=status.HTTP_404_NOT_FOUND,
# #             detail=f"User with id {user_id} not found"
# #         )
    

# #     # Check if a payslip already exists
# #     existing_payslip = db.query(Payslip).filter_by(
# #         user_id=user_id, month=month, year=year
# #     ).first()

# #     if existing_payslip:
# #         raise HTTPException(
# #             status_code=400,
# #             detail=f"Payslip for user {user_id} for Given Month and Year is already exists."
# #         )

# #     pdf_bytes = await file.read()
# #     svc = PayslipService(db)
# #     rag = RAGPipeline()

# #     try:
# #         payslip = svc.create_payslip_with_pdf(
# #             user_id=user_id,
# #             month=month,
# #             year=year,
# #             gross_salary=gross_salary,
# #             deductions=deductions,
# #             net_salary=net_salary,
# #             bonuses=bonuses,
# #             pdf_bytes=pdf_bytes,
# #             filename=file.filename,
# #         )
        

# #         rag.index_pdf(
# #         pdf_path=payslip.pdf_url,
# #         metadata={
# #         "doc_id": f"payslip-{payslip.id}",
# #         "user_id": payslip.user_id,
# #         "type": "payslip",
# #         "month": month.value,   
# #         "year": payslip.year
# #     }
# # )


# #     except ValueError as e:
# #         raise HTTPException(status_code=400, detail=str(e))
# #     except Exception as e:
# #         raise HTTPException(
# #             status_code=500,
# #             detail=f"Failed to process payslip: {str(e)}"
# #         )

# #     return {
# #         "success": True,
# #         "message": "Payslip uploaded and indexed successfully",
# #         "data": {
# #             "payslip_id": payslip.id,
# #             "pdf_url": payslip.pdf_url
# #         },
# #         "error": None
# #     }



# # @router.get("/get_payslip/{user_id}/{month}/{year}", status_code=status.HTTP_200_OK)
# # def get_payslips(
# #     user_id: int,
# #     month: str,
# #     year: int,
# #     db: Session = Depends(get_db),
# #     current_user=Depends(get_current_user)
# # ):
# #     svc = PayslipService(db)

# #     # User can view only their own payslip
# #     if user_id == current_user.id or current_user.role in ["hr", "admin"]:
# #         res = svc.get_payslip_for_user_month(user_id=user_id, month=month, year=year)
# #         if not res:
# #             raise HTTPException(
# #                 status_code=status.HTTP_404_NOT_FOUND,
# #                 detail="Payslip not found"
# #             )
# #         return {
# #             "success": True,
# #             "message": "Payslip retrieved successfully",
# #             "data": res,
# #             "error": None
# #         }
# #     else:
# #         raise HTTPException(
# #             status_code=status.HTTP_403_FORBIDDEN,
# #             detail="You are not authorized to view this payslip"
# #         )

# # # ------------------------- Delete Payslip -------------------------
# # @router.delete(
# #     "/delete_payslips/{user_id}/{month}/{year}",
# #     #dependencies=[Depends(require_roles("admin", "hr"))]
# # )
# # def delete_payslips(
# #     user_id: int,
# #     month: MonthEnum,
# #     year: int,
# #     db: Session = Depends(get_db)
# # ):
# #     svc = PayslipService(db)

# #     payslip = svc.payslip_id(
# #         user_id=user_id,
# #         month=month.value,
# #         year=year
# #     )

# #     if not payslip:
# #         raise HTTPException(status_code=404, detail="Payslip not found")
    
# #     v_d=delete_payslip_vectors(payslip)
# #     d_d=svc.delete_payslip(user_id, month.value, year)
    

# #     if v_d and d_d:
# #         return {
# #             "success": True,
# #             "message": "Payslip deleted successfully"
# #         }
    
# #     else:
# #         return {
# #             'success':False,
# #             'messege':"internal error"
# #         }








# # # @router.delete("/delete_payslips/{user_id}/{month}/{year}", status_code=status.HTTP_200_OK,dependencies=[Depends(require_roles("admin",'hr'))])
# # # def delete_payslips(
# # #     user_id: int,
# # #     month: MonthEnum,
# # #     year: int,
# # #     db: Session = Depends(get_db),
# # #     current_user=Depends(get_current_user)
# # # ):
# # #     # if current_user.role.lower() != "hr":
# # #     #     raise HTTPException(
# # #     #         status_code=status.HTTP_403_FORBIDDEN,
# # #     #         detail="You don't have permission to delete payslips"
# # #     #     )

# # #     svc = PayslipService(db)
# # #     vb=delete_payslips_by_ids(user_id=user_id, month=month.name, year=year)

# # #     deleted = svc.delete_payslip(user_id=user_id, month=month.name, year=year)
# # #     # Remove from vector DB

# # #     if not deleted and not vb:
# # #         raise HTTPException(
# # #             status_code=status.HTTP_404_NOT_FOUND,
# # #             detail="Payslip not found"
# # #         )

# # #     return {
# # #         "success": True,
# # #         "message": "Payslip deleted successfully",
# # #         "data": {"user_id": user_id, "month": month, "year": year},
# # #         "error": None
# # #     }

                    



# # # @router.post("/upload",dependencies=[Depends(require_permission("payslips.upload"))])
# # # async def upload_payslip(
# # #     user_id: int = Form(...),
# # #     month: str = Form(...),
# # #     year: int = Form(...),
# # #     gross_salary: float = Form(...),
# # #     deductions: float = Form(...),
# # #     net_salary: float = Form(...),
# # #     bonuses: float = Form(0.0),
# # #     file: UploadFile = File(...),
# # #     db: Session = Depends(get_db),
# # #     current_user = Depends(get_current_user)):

# # #     pdf_bytes = await file.read()
# # #     svc = PayslipService(db)
# # #     try:
# # #         payslip = svc.create_payslip_with_pdf(
# # #             user_id=user_id,
# # #             month=month,
# # #             year=year,
# # #             gross_salary=gross_salary,
# # #             deductions=deductions,
# # #             net_salary=net_salary,
# # #             bonuses=bonuses,
# # #             pdf_bytes=pdf_bytes,
# # #             filename=file.filename
# # #         )
# # #     except ValueError as e:
# # #         raise HTTPException(status_code=400, detail=str(e))

# # #     return {"message": "Payslip uploaded", "payslip_id": payslip.id, "pdf_url": payslip.pdf_url}

