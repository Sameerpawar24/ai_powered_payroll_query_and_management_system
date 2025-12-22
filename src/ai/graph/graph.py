from langgraph.graph import StateGraph, END
from src.ai.graph.state import PayrollGraphState
from src.ai.graph.nodes import (
    validate_query,
    retrieve_personal_docs,
    retrieve_policy_docs,
    generate_answer,
    format_response,
    no_result,
)
from src.ai.graph.router import route_query


def build_payroll_graph():
    graph = StateGraph(PayrollGraphState)

    graph.add_node("validate", validate_query)
    graph.add_node("personal", retrieve_personal_docs)
    graph.add_node("policy", retrieve_policy_docs)
    graph.add_node("no_result", no_result)
    graph.add_node("answer", generate_answer)
    graph.add_node("format", format_response)

    graph.set_entry_point("validate")

    graph.add_conditional_edges(
        "validate",
        route_query,
        {
            "personal": "personal",
            "policy": "policy",
            "unknown": "no_result",
        },
    )

    graph.add_edge("personal", "answer")
    graph.add_edge("policy", "answer")
    graph.add_edge("answer", "format")
    graph.add_edge("no_result", "format")
    graph.add_edge("format", END)

    return graph.compile()


