from fastapi import APIRouter
from fastapi import status
from src.utils.role_utils import RoleEnum
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from src.models.user import User
from src.models.RBAC.user_role import UserRole
from sqlalchemy.orm import Session
from src.core.deps import get_current_user,require_roles
from src.database.session import get_db
from src.service.rbac_service import assign_role_to_user


router=APIRouter(prefix="/rbac",tags=['RBAC'])

@router.post('/assign_role',dependencies=[Depends(require_roles("admin"))])
def assign_role(user_id: int, role: RoleEnum, db: Session = Depends(get_db),
                 current_user=Depends(get_current_user) ):
   user=db.query(User).filter(user_id==User.id).first()
   if not user:
      raise  HTTPException(
            status_code=404,
            detail="User not found")
   
   if user.role==role.value:
            raise  HTTPException(
            status_code=404,
            detail=f"User have already have in {role.value} role")
      
   
   assingn=assign_role_to_user(db=db,user_id=user_id,role=role)
   if assingn:
    return{"status_code": 200, "details":{"message": f"Role assigned to user {user_id}"}}
   

@router.post('/remove_role',dependencies=[Depends(require_roles("admin"))])
def remove_role(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.role == RoleEnum.employee.value:
        raise HTTPException(
            status_code=400,
            detail="User already has default employee role"
        )

    user.role = RoleEnum.employee.value
    db.commit()
    db.refresh(user)
     
    user_role=db.query(UserRole).filter(user_id==UserRole.user_id).first()

    db.delete(user_role)
    db.commit()
    return {
        "status_code": 200,
        "details": {
            "message": f"Role is removed for user {user_id}"
        }
    }

    
        
    




