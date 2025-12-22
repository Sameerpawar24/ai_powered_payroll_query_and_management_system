from sqlalchemy.orm import Session
from src.models.policies import Policy
from src.schemas.policy_schema import PolicyCreate

class PolicyService:
    def __init__(self, db: Session):
        self.db = db

    def create_policy(self, payload: PolicyCreate) -> Policy:
        policy = Policy(
            title=payload.title,
            content=payload.content
        )
        self.db.add(policy)
        self.db.commit()
        self.db.refresh(policy)
        return policy

    def get_policy(self, policy_id: int) -> Policy | None:
        return self.db.query(Policy).filter(
            Policy.id == policy_id
        ).first()
    

    def delete_policy(self,policy_id:int):
        policy =self.db.query(Policy).filter(policy_id==Policy.id).first()
        if not policy:
            return None
        
        self.db.delete(policy)
        self.db.commit()

        return True
        
            