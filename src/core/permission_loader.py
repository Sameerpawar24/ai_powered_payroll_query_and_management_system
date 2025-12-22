from src.database.session import SessionLocal
from src.models.user import User
from src.models.RBAC.role_permission import RolePermission
from src.models.RBAC.user_permission import UserPermission
from src.models.RBAC.user_role import UserRole

def load_user_permissions(user_id: int):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return set()

        role_perms = (
            db.query(RolePermission)
            .join(UserRole, UserRole.role_id == RolePermission.role_id)
            .filter(UserRole.user_id == user_id)
            .all()
        )
        role_perm_names = {rp.permission.name for rp in role_perms if rp.permission and rp.permission.name}

        user_perms = (
            db.query(UserPermission)
            .filter(UserPermission.user_id == user_id)
            .all()
        )
        user_perm_names = {up.permission.name for up in user_perms if up.permission and up.permission.name}

        return role_perm_names.union(user_perm_names)
    finally:
        db.close()
