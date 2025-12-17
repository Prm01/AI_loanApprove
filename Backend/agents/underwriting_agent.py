from mock_apis.credit_bureau import fetch_score
from services.rules_engine import is_eligible

def underwrite():
    score = fetch_score()
    status = "APPROVED" if is_eligible(score) else "REJECTED"
    return {"status": status, "score": score}
