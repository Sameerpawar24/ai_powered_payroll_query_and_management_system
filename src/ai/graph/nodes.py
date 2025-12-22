from src.ai.rag_pipeline import RAGPipeline
from src.ai.prompt import prompt
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(model="compound-beta-mini")


def validate_query(state):
    if not state["query"].strip():
        state["answer"] = "Please provide a valid query."
    return state


def retrieve_personal_docs(state):
    rag = RAGPipeline()

    filters = {
        "$and": [
            {"type": "payslip"},
            {"user_id": state["user_id"]}
        ]
    }

    context = rag.query(
        query_text=state["query"],
        filters=filters
    )


    if not context.strip():
        state["answer"] = "No record found for the given period."
        return state

    state["context"] = context
    return state


def retrieve_policy_docs(state):
    rag = RAGPipeline()

    filters = {
        "type": "Policy"
    }

    state["context"] = rag.query(
        query_text=state["query"],
        filters=filters
    )
    return state


def generate_answer(state):
    if not state.get("context"):
        state["answer"] =  "No record found for the given period."
        return state

    final_prompt = prompt.invoke({
        "context": state["context"],
        "question": state["query"]
    })

    response = llm.invoke(final_prompt)
    state["answer"] = response.content
    return state


def no_result(state):
    state["answer"] = "No record found for the given query."
    state["context"] = None
    state["query_type"] = "unknown"
    return state

def format_response(state):
    return {
        "success": True,
        "query_type": state.get("query_type"),
        "answer": state.get("answer"),
    }





# from src.ai.rag_pipeline import RAGPipeline
# from src.ai.prompt import prompt
# from langchain_groq import ChatGroq

# llm = ChatGroq(model="compound-beta-mini")


# def validate_query(state):
#     if not state["query"].strip():
#         state["answer"] = "Please provide a valid query."
#     return state


# def retrieve_personal_docs(state):
#     rag = RAGPipeline()

#     # Qdrant filter: flat dict
#     filters = {
#         "type": "payslip",
#         "user_id": state["user_id"]
#     }

#     state["context"] = rag.query(
#         query_text=state["query"],
#         filters=filters
#     )
#     return state


# def retrieve_policy_docs(state):
#     rag = RAGPipeline()

#     filters = {
#         "type": "Policy"
#     }

#     state["context"] = rag.query(
#         query_text=state["query"],
#         filters=filters
#     )
#     return state


# def generate_answer(state):
#     if not state.get("context"):
#         state["answer"] = "No record found for the given period."
#         return state

#     final_prompt = prompt.invoke({
#         "context": state["context"],
#         "question": state["query"]
#     })

#     response = llm.invoke(final_prompt)
#     state["answer"] = response.content
#     return state


# def no_result(state):
#     state["answer"] = "No record found for the given query."
#     state["context"] = None
#     state["query_type"] = "unknown"
#     return state


# def format_response(state):
#     return {
#         "success": True,
#         "query_type": state.get("query_type"),
#         "answer": state.get("answer"),
#     }






















# # llm = ChatGroq(model="compound-beta-mini")


# # def validate_query(state):
# #     if not state["query"].strip():
# #         state["answer"] = "Please provide a valid query."
# #     return state


# # def retrieve_personal_docs(state):
# #     rag = RAGPipeline()

# #     filters = {
# #         "type": "payslip",
# #         "user_id": state["user_id"]
# #     }

# #     if state.get("month"):
# #         filters["month"] = state["month"]

# #     if state.get("year"):
# #         filters["year"] = state["year"]

# #     context = rag.query(
# #         query_text=state["query"],
# #         filters=filters
# #     )

# #     state["context"] = context
# #     return state




# # def retrieve_policy_docs(state):
# #     rag = RAGPipeline()
# #     context = rag.query(
# #         query_text=state["query"],
# #         filters={"type": "policy"}
# #     )
# #     state["context"] = context
# #     return state




# # def no_result(state):
# #     state["answer"] = "No record found for the given query."
# #     return state


# # def generate_answer(state):
# #     if not state.get("context"):
# #         state["answer"] = "No record found for the given period."
# #         return state

# #     final_prompt = prompt.invoke(
# #         {"context": state["context"], "question": state["query"]}
# #     )
# #     response = llm.invoke(final_prompt)
# #     state["answer"] = response.content
# #     return state


# # def format_response(state):
# #     return {
# #         "success": True,
# #         "query_type": state.get("query_type"),
# #         "answer": state.get("answer")
# #     }
