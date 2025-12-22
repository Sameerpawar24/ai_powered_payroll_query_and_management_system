from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from fastapi import status
from src.database.session import get_db
from src.ai.rag_pipeline import RAGPipeline
from src.core.deps import get_current_user, require_permission,require_roles
from src.schemas.policy_schema import PolicyCreate,PolicyOut
from src.service.policy_service import PolicyService
from src.service.vectordb_service import delete_policy_by_ids


router=APIRouter(prefix="/policies",tags=["Policy"])



@router.post("/upload_policy", status_code=status.HTTP_201_CREATED,dependencies=[Depends(require_roles("admin",'hr'))])
async def upload_policy(
    title: str = Form(...),
    content: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    svc = PolicyService(db)
    rag = RAGPipeline()

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    policy = svc.create_policy(
        PolicyCreate(title=title, content=content)
    )
    file_path = f"upload\policy\{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    rag.index_pdf(
        pdf_path=file_path,
        metadata={
            "doc_id": policy.id,
            "type": "Policy",
            "scope": "global"
        }
    )

    return {
        "success": True,
        "message": "Policy uploaded and indexed successfully",
        "data": {"policy_id": policy.id}
    }



@router.get("/get_policy")
def get_policy(policy_id:int,db: Session = Depends(get_db)):
    svc = PolicyService(db)
    try:
        retrived = svc.get_policy(policy_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Policy is Not Found"
        )

    if not retrived:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Policy Not Found"
        )

    return {
        "success": True,
        "message": "Policy Found Successfully",
        "data":{"id":retrived.id,
                "title":retrived.title,
                "content":retrived.content}
    }



@router.delete("/delete_policy/{policy_id}",dependencies=[Depends(require_roles("admin",'hr'))])
def delete_policy(policy_id:int,db:Session=Depends(get_db)):
    svc=PolicyService(db)

    deleted_policy_vdb=delete_policy_by_ids(policy_id)
    deleted_policy_db=svc.delete_policy(policy_id=policy_id)

    
    if deleted_policy_db and deleted_policy_db:
        return   {
            "success": True,
            "message": "Policy Deleted Successfully",
        }


    raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Policy Not Found"
        )











# @router.post('/upload_policy_pdf')
# def upload_policy_pdf(file: UploadFile = File(...)):
#     rag=RAGPipeline()
#     try:
#         rag.index_pdf(
#             pdf_path=file.filename,
#             metadata={             
#                 "type": "Policy",
#             }
#         )
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="Internal server error while uploading policy"
#         )

