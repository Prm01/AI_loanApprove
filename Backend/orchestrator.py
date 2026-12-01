"""Master agent: runs the conversation and hands each step to the right worker agent.

    Sales -> Verification -> Underwriting -> Sanction

Each turn returns the reply text plus structured data the UI uses: which agent is active,
quick-reply buttons, and the decision once there is one.
"""
import threading
import uuid

from agents import sales_agent, sanction_agent, underwriting_agent, verification_agent
from services import db
from services.rules_engine import inr

STAGE_AGENT = {
    "name": "sales", "amount": "sales", "tenure": "sales",
    "phone": "verification", "pan": "verification",
    "salary": "underwriting", "counter": "underwriting",
    "done": "sanction",
}

_sessions: dict[str, dict] = {}
_lock = threading.Lock()


def _reply(session, text, quick=None, **extra):
    stage = session["stage"]
    return {"reply": text, "stage": stage, "agent": STAGE_AGENT.get(stage, "sales"),
            "quick_replies": quick or [], **extra}


def handle(session_id: str, message: str) -> dict:
    with _lock:
        session = _sessions.setdefault(session_id, {"stage": "start"})
    text = (message or "").strip()

    if session["stage"] != "start" and sales_agent.wants_to_restart(text):
        _sessions.pop(session_id, None)
        return handle(session_id, "")

    stage = session["stage"]

    if stage == "start":
        session["stage"] = "name"
        db.log_event(session_id, "sales", "conversation_started")
        return _reply(session, "Hi! I'm your personal loan assistant. I can get you a decision in about two minutes. "
                               "What's your full name?")

    if stage == "name":
        if len(text) < 2:
            return _reply(session, "Please tell me your full name.")
        session["name"] = text.title()
        session["stage"] = "amount"
        return _reply(session, f"Nice to meet you, {session['name'].split()[0]}. How much would you like to borrow?",
                      ["₹1 lakh", "₹3 lakh", "₹5 lakh", "₹10 lakh"])

    if stage == "amount":
        amount = sales_agent.parse_amount(text)
        problem = sales_agent.check_amount(amount)
        if problem:
            return _reply(session, problem, ["₹1 lakh", "₹3 lakh", "₹5 lakh"])
        session["amount"] = amount
        session["stage"] = "tenure"
        db.log_event(session_id, "sales", "amount_captured", {"amount": amount})
        return _reply(session, f"{inr(amount)}, noted. Over how many years would you like to repay?",
                      ["1 year", "2 years", "3 years", "5 years"])

    if stage == "tenure":
        months = sales_agent.parse_tenure(text)
        problem = sales_agent.check_tenure(months)
        if problem:
            return _reply(session, problem, ["1 year", "3 years", "5 years"])
        session["tenure"] = months
        session["stage"] = "phone"
        db.log_event(session_id, "sales", "tenure_captured", {"months": months})
        return _reply(session, "Thanks. Now I'll verify you. What's your 10-digit mobile number?")

    if stage == "phone":
        phone = verification_agent.normalise_phone(text)
        if not verification_agent.valid_phone(phone):
            return _reply(session, "That doesn't look like an Indian mobile number. Please enter 10 digits starting with 6 to 9.")
        session["phone"] = phone
        record = verification_agent.kyc(phone)
        if record:
            session.update(name=record["name"], pan=record["pan"], city=record["city"],
                           crm_limit=record["pre_approved_limit"], existing=True)
            db.log_event(session_id, "verification", "kyc_verified_from_crm", {"phone": phone, "city": record["city"]})
            note = (f"Found you in our records: {record['name']}, {record['city']}. Your KYC is already on file, "
                    f"so no documents needed.")
            return _underwrite(session_id, session, prefix=note)
        session.update(existing=False, crm_limit=None)
        session["stage"] = "pan"
        db.log_event(session_id, "verification", "new_customer", {"phone": phone})
        return _reply(session, "You're new to us, welcome! Please share your PAN so I can check your credit record.")

    if stage == "pan":
        pan = verification_agent.normalise_pan(text)
        if not verification_agent.valid_pan(pan):
            return _reply(session, "A PAN has 10 characters, like ABCDE1234F. Please check and try again.")
        session["pan"] = pan
        db.log_event(session_id, "verification", "pan_verified", {"pan": pan[:2] + "XXXXXX" + pan[-2:]})
        return _underwrite(session_id, session, prefix="PAN verified.")

    if stage == "salary":
        salary = sales_agent.parse_amount(text)
        if not salary or salary < 10_000:
            return _reply(session, "Please enter your monthly take-home salary, for example 60000.")
        session["salary"] = salary
        db.log_event(session_id, "underwriting", "salary_captured", {"monthly_salary": salary})
        return _underwrite(session_id, session)

    if stage == "counter":
        offer = session.get("counter_offer")
        if text.lower().startswith(("yes", "ok", "sure", "y")) and offer:
            session["amount"] = offer
            session.pop("counter_offer", None)
            db.log_event(session_id, "underwriting", "counter_offer_accepted", {"amount": offer})
            return _underwrite(session_id, session, prefix=f"Applying for {inr(offer)} instead.")
        return _finish(session_id, session, session["last_decision"], session["score"], session["limit"],
                       prefix="No problem.")

    if stage == "done":
        return _reply(session, "Your application is complete. Type “start over” to apply for another loan.",
                      ["Start over"], decision=session.get("result"))

    return _reply(session, "Sorry, I lost track. Type “start over” to begin again.", ["Start over"])


def _underwrite(session_id, session, prefix=""):
    score, limit, decision = underwriting_agent.underwrite(
        pan=session["pan"], amount=session["amount"], tenure=session["tenure"],
        crm_limit=session.get("crm_limit"), monthly_salary=session.get("salary"))
    session.update(score=score, limit=limit, last_decision=decision)
    db.log_event(session_id, "underwriting", "decision", {
        "status": decision.status, "score": score, "limit": limit, "amount": session["amount"]})
    lead = (prefix + " ") if prefix else ""

    if decision.status == "NEEDS_SALARY":
        session["stage"] = "salary"
        return _reply(session, f"{lead}Your credit score is {score}. {inr(session['amount'])} is above your "
                               f"pre-approved limit of {inr(limit)}, but I can still approve it with salary proof. "
                               f"What is your monthly take-home salary?",
                      decision=_decision_view(session, decision))

    if decision.status == "REJECTED" and decision.counter_offer and decision.counter_offer < session["amount"]:
        session["stage"] = "counter"
        session["counter_offer"] = decision.counter_offer
        return _reply(session, f"{lead}I can't approve {inr(session['amount'])}: {decision.reasons[-1]} "
                               f"I can offer {inr(decision.counter_offer)} instead. Would you like that?",
                      [f"Yes, apply for {inr(decision.counter_offer)}", "No, thanks"],
                      decision=_decision_view(session, decision))

    return _finish(session_id, session, decision, score, limit, prefix=prefix)


def _finish(session_id, session, decision, score, limit, prefix=""):
    app = {
        "id": "LN" + uuid.uuid4().hex[:8].upper(),
        "session_id": session_id,
        "created_at": db.now(),
        "name": session["name"],
        "phone": session["phone"],
        "pan": session["pan"],
        "city": session.get("city"),
        "existing_customer": int(session.get("existing", False)),
        "amount": session["amount"],
        "tenure_months": session["tenure"],
        "monthly_salary": session.get("salary"),
        "credit_score": score,
        "pre_approved_limit": limit,
        "status": "APPROVED" if decision.status == "APPROVED" else "REJECTED",
        "interest_rate": decision.rate,
        "emi": decision.emi,
        "reasons": decision.reasons,
        "letter_file": None,
    }
    lead = (prefix + " ") if prefix else ""
    if app["status"] == "APPROVED":
        app["letter_file"] = sanction_agent.generate_sanction(app)
        db.log_event(session_id, "sanction", "letter_generated", {"application_id": app["id"]})
        text = (f"{lead}Approved! {inr(app['amount'])} for {app['tenure_months']} months at {app['interest_rate']}% "
                f"a year. Your EMI is {inr(app['emi'])}. Your sanction letter is ready to download.")
    else:
        text = f"{lead}I'm sorry, I can't approve this loan. {decision.reasons[-1]}"
    db.save_application(app)
    session["stage"] = "done"
    session["result"] = _decision_view(session, decision, app)
    return _reply(session, text, ["Start over"], decision=session["result"])


def _decision_view(session, decision, app=None):
    view = {
        "status": app["status"] if app else decision.status,
        "amount": session["amount"],
        "tenure_months": session["tenure"],
        "credit_score": session.get("score"),
        "pre_approved_limit": session.get("limit"),
        "interest_rate": decision.rate,
        "emi": decision.emi,
        "reasons": decision.reasons,
        "counter_offer": decision.counter_offer,
    }
    if app:
        view["application_id"] = app["id"]
        if app["letter_file"]:
            view["letter_url"] = f"/sanction/{app['id']}"
    return view
