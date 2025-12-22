def route_query(state: dict) -> str:
    q = state["query"].lower()

    if any(k in q for k in ["salary", "payslip", "deduction", "net", "gross,'money,'month salary"]):
        return "personal"

    if any(k in q for k in ["policy", "leave", "bonus policy", "hr rule",'policies']):
        return "policy"

    return "unknown"
