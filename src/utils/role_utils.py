from sqlalchemy import Enum
import enum

class RoleEnum(str, enum.Enum):
    admin = "admin"
    hr = "hr"                                                             
    employee = "employee"