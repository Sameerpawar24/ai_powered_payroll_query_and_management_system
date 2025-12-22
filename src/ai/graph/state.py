from typing import TypedDict, Optional

class PayrollGraphState(TypedDict):
    query: str
    user_id: int
    query_type: Optional[str]
    context: Optional[str]
    answer: Optional[str]
