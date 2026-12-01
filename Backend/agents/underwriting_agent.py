"""Underwriting agent: pulls the bureau score, sets the limit and applies the credit policy."""
from mock_apis.credit_bureau import fetch_score
from services import rules_engine


def underwrite(*, pan: str, amount: int, tenure: int, crm_limit: int | None, monthly_salary: int | None = None):
    score = fetch_score(pan)
    limit = crm_limit if crm_limit is not None else rules_engine.new_customer_limit(score)
    decision = rules_engine.evaluate(amount=amount, tenure=tenure, score=score, limit=limit,
                                     monthly_salary=monthly_salary)
    return score, limit, decision
