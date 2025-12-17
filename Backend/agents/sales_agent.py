def sales_agent(text: str):
    if "loan" in text.lower():
        return "APPLY_LOAN"
    return "CHAT"
