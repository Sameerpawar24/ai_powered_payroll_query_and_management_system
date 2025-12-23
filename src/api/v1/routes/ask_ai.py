# ------------------------- AI Query -------------------------
from src.ai.graph.graph import build_payroll_graph
from src.core.deps import get_current_user
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from fastapi import status
from src.ai.rag_pipeline import RAGPipeline
from src.core.deps import get_current_user, require_permission,require_roles
from src.schemas.chat_schema import QueryIn
from src.utils.ai_cache import get_ai_cache, set_ai_cache
from src.ai.prompt import prompt
from langchain_groq import ChatGroq

graph = build_payroll_graph()

router = APIRouter(prefix="/chat",tags=["Ask AI"])

llm = ChatGroq(model="openai/gpt-oss-120b")



@router.post("/ask")
def ask_ai(
    payload: QueryIn,
    current_user=Depends(get_current_user)
):
    
    cached = get_ai_cache(current_user.id, payload.query)
    if cached:
        cached["cached"] = True
        return cached


    state = {
        "query": payload.query,
        "user_id": current_user.id,
        "query_type": None,
        "context": None,
        "answer": None
    }

    result = graph.invoke(state)

    response = {
        "query": payload.query,
        "answer": result["answer"],
        "cached": False
    }


    set_ai_cache(current_user.id, payload.query, response)

    return response











# @router.post("/ask", status_code=status.HTTP_200_OK)
# def ask_ai(
#     payload: QueryIn,
#     current_user=Depends(get_current_user)
# ):
#     state = {
#         "query": payload.query,
#         "user_id": current_user.id,
#         "query_type": None,
#         "context": None,
#         "answer": None,
#     }

#     result = graph.invoke(state)
#     return {
#         "query": result.get("query"),
#         "answer": result.get("answer"),
#     }