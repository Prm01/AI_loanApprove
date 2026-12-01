"""Whole conversations through the API, one per decision path."""


def test_existing_customer_within_limit_gets_letter(chat, client):
    *_, last = chat("Aarav Sharma", "3 lakh", "3 years", "9876543210")
    d = last["decision"]
    assert d["status"] == "APPROVED" and d["credit_score"] == 812 and d["interest_rate"] == 10.5
    assert last["agent"] == "sanction" and "Approved" in last["reply"]
    pdf = client.get(d["letter_url"])
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    app = client.get(f"/applications/{d['application_id']}").json()
    assert app["status"] == "APPROVED" and app["existing_customer"] is True
    agents = [e["agent"] for e in app["audit"]]
    assert agents[0] == "sales" and "verification" in agents and agents[-1] == "sanction"


def test_above_limit_asks_salary_then_approves(chat):
    out = chat("Diya", "5 lakh", "5 years", "9123456780", "90000")
    assert out[-2]["stage"] == "salary" and out[-2]["agent"] == "underwriting"
    assert out[-1]["decision"]["status"] == "APPROVED"


def test_low_score_is_rejected_with_reason(client, chat):
    *_, last = chat("Rohan", "1 lakh", "2 years", "9988776655")
    assert last["decision"]["status"] == "REJECTED"
    assert "655" in last["reply"]
    assert "letter_url" not in last["decision"]
    assert client.get(f"/sanction/{last['decision']['application_id']}").status_code == 404


def test_over_twice_limit_counter_offer_accepted(chat):
    out = chat("Kabir", "5 lakh", "3 years", "9700011122")
    assert out[-1]["stage"] == "counter" and out[-1]["decision"]["counter_offer"] == 300_000
    out = chat("Kabir", "5 lakh", "3 years", "9700011122", "Yes")
    assert out[-1]["stage"] == "salary"  # 3 lakh is still above the 1.5 lakh limit
    out = chat("Kabir", "5 lakh", "3 years", "9700011122", "Yes", "70000")
    assert out[-1]["decision"]["status"] == "APPROVED" and out[-1]["decision"]["amount"] == 300_000


def test_new_customer_goes_through_pan(chat):
    out = chat("Neha Gupta", "1 lakh", "1 year", "9000000001", "ABCDE1234F")
    assert out[4]["stage"] == "pan"
    assert out[-1]["decision"]["status"] in {"APPROVED", "REJECTED"}


def test_bad_inputs_are_asked_again(chat):
    out = chat("Asha", "lots", "2 lakh", "100 years", "2 years", "12345", "9876543210")
    assert out[2]["stage"] == "amount" and out[4]["stage"] == "tenure" and out[6]["stage"] == "phone"
    assert out[-1]["decision"]["status"] == "APPROVED"


def test_start_over_resets(chat):
    out = chat("Asha", "start over")
    assert out[-1]["stage"] == "name"
