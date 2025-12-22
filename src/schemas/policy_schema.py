from pydantic import BaseModel

class PolicyCreate(BaseModel):
    title: str
    content: str

class PolicyOut(BaseModel):
    id: int
    title: str
    content: str

    class Config:
        orm_mode = True
