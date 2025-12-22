from sqlalchemy.orm import Session
from src.models.RBAC.role import Role
from src.models.RBAC.permission import Permission
from src.models.RBAC.role_permission import RolePermission
from src.models.RBAC.role import Role
from src.models.user import User
from src.models.RBAC.user_role import UserRole
from src.utils.role_utils import RoleEnum
from src.models.RBAC.user_permission import UserPermission
from typing import Set



# -----------------------------
# Role & Permission Management
# -----------------------------
def create_role(db: Session, name: str, description: str = None) -> Role:
    """
    Creates a new role. Returns existing role if already present.
    """
    existing = db.query(Role).filter(Role.name == name).first()
    if existing:
        return existing
    role = Role(name=name, description=description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

def create_permission(db: Session, name: str, description: str = None) -> Permission:
    """
    Creates a new permission. Returns existing permission if already present.
    """
    existing = db.query(Permission).filter(Permission.name == name).first()
    if existing:
        return existing
    permission = Permission(name=name, description=description)
    db.add(permission)
    db.commit()
    db.refresh(permission)
    return permission

# -----------------------------
# Assignments
# -----------------------------
def assign_permission_to_role(db: Session, role_id: int, permission_id: int) -> RolePermission:
    """
    Assigns a permission to a role. Returns existing assignment if already present.
    """
    existing = db.query(RolePermission).filter(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    ).first()
    if existing:
        return existing
    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(rp)
    db.commit()
    db.refresh(rp)
    return rp

def assign_role_to_user(db: Session, user_id: int, role: RoleEnum) -> UserRole:
    """
    Assigns a role to a user. Returns existing assignment if already present.
    """

    role_obj = db.query(Role).filter(Role.name == role).first()
    if not role_obj:
        raise ValueError(f"Role '{role}' does not exist")

    existing = (
        db.query(UserRole)
        .filter(
            UserRole.user_id == user_id,
            UserRole.role_id == role_obj.id
        )
        .first()
    )
    if existing:
        return {"Role is already assign to the User"}

    ur = UserRole(user_id=user_id, role_id=role_obj.id)
    db.add(ur)

    db.query(User).filter(User.id == user_id).update(
        {User.role: role},
        synchronize_session=False
    )

    db.commit()
    db.refresh(ur)
    return ur

def assign_permission_to_role(db: Session, role_id: int, permission_id: int):
    exists = db.query(RolePermission).filter(RolePermission.role_id == role_id, RolePermission.permission_id == permission_id).first()
    if exists:
        return exists
    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(rp)
    db.commit()
    db.refresh(rp)
    return rp

# -----------------------------
# Permission Queries
# -----------------------------
def get_permissions_for_role(db: Session, role_name: str) -> Set[str]:
    """
    Returns all permissions associated with a role.
    """
    rows = (
        db.query(Permission.name)
        .join(RolePermission, Permission.id == RolePermission.permission_id)
        .join(Role, Role.id == RolePermission.role_id)
        .filter(Role.name == role_name)
        .all()
    )
    return {r[0] for r in rows}

def get_user_direct_permissions(db: Session, user_id: int) -> Set[str]:
    """
    Returns all permissions directly assigned to a user.
    Only includes allowed permissions (is_allowed=True).
    """
    rows = (
       db.query(Permission.name)
        .join(UserPermission, Permission.id == UserPermission.permission_id)
        .filter(UserPermission.user_id == user_id)
        .all()
    )
    return {r[0] for r in rows if r[1]}

def get_effective_permissions(db: Session, user_id: int, role_name: str) -> Set[str]:
    """
    Returns the union of role permissions and user direct permissions.
    """
    role_perms = get_permissions_for_role(db,role_name)
    user_perms = get_user_direct_permissions(db,user_id)
    return role_perms.union(user_perms)



# def delete_role(db:Session,user_id:int,role_id=int):
#     user=db.query(User).filter(user_id==User.id).first()
#     if user:
#         user_role=User()






# class RBACService:
#     def __init__(self, db: Session):
#         self.db = db

#     def create_role(self, name: str, description: str = None):
#         existing = self.db.query(Role).filter(Role.name == name).first()
#         if existing:
#             return existing
#         r = Role(name=name, description=description)
#         self.db.add(r)
#         self.db.commit()
#         self.db.refresh(r)
#         return r

#     def create_permission(self, name: str, description: str = None):
#         existing = self.db.query(Permission).filter(Permission.name == name).first()
#         if existing:
#             return existing
#         p = Permission(name=name, description=description)
#         self.db.add(p)
#         self.db.commit()
#         self.db.refresh(p)
#         return p

#     def assign_permission_to_role(self, role_id: int, permission_id: int):
#         exists = self.db.query(RolePermission).filter(RolePermission.role_id == role_id, RolePermission.permission_id == permission_id).first()
#         if exists:
#             return exists
#         rp = RolePermission(role_id=role_id, permission_id=permission_id)
#         self.db.add(rp)
#         self.db.commit()
#         self.db.refresh(rp)
#         return rp

#     def assign_role_to_user(self, user_id: int, role_id: int):
#         exists = self.db.query(UserRole).filter(UserRole.user_id == user_id, UserRole.role_id == role_id).first()
#         if exists:
#             return exists
#         ur = UserRole(user_id=user_id, role_id=role_id)
#         self.db.add(ur)
#         self.db.commit()
#         self.db.refresh(ur)
#         return ur

#     def assign_permission_to_user(self, user_id: int, permission_id: int):
#         exists = self.db.query(UserPermission).filter(UserPermission.user_id == user_id, UserPermission.permission_id == permission_id).first()
#         if exists:
#             return exists
#         up = UserPermission(user_id=user_id, permission_id=permission_id)
#         self.db.add(up)
#         self.db.commit()
#         self.db.refresh(up)
#         return up
    
#     # Role permissions
#     def get_permissions_for_role(db: Session, role_name: str) -> Set[str]:
#         rows = (
#         db.query(Permission.name)
#         .join(RolePermission, Permission.id == RolePermission.permission_id)
#         .filter(Role.name == role_name)
#         .all()
#         )
#         return {r[0] for r in rows}

# # User direct permissions
#     def get_user_direct_permissions(db: Session, user_id: int) -> Set[str]:
#         rows = (
#         db.query(Permission.name, UserPermission.is_allowed)
#         .join(UserPermission, Permission.id == UserPermission.permission_id)
#         .filter(UserPermission.user_id == user_id)
#         .all()
#         )
#         return {r[0] for r in rows if r[1]}

# # Effective permissions = role + user direct
#     def get_effective_permissions(db: Session, user_id: int, role_name: str) -> Set[str]:
#         role_perms = get_permissions_for_role(db, role_name)
#         user_perms = get_user_direct_permissions(db, user_id)
#         return role_perms.union(user_perms)