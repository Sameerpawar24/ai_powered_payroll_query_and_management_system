from sqlalchemy.orm import Session
from src.models.logs import Log

class AILogService:
    def __init__(self, db: Session):
        self.db = db

    def log(
        self,
        user_id: int,
        endpoint: str,
        method: str,
        response_time_ms: int,
        ai_response: str = None,
    ):
        entry = Log(
            user_id=user_id,
            endpoint=endpoint,
            method=method,
            response_time_ms=response_time_ms,
            ai_response=ai_response,
        )
        self.db.add(entry)
        self.db.commit()
