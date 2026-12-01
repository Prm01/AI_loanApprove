import pytest

from services import rules_engine as r


def test_emi_matches_the_standard_formula():
    # 5 lakh, 12% a year, 36 months -> Rs 16,607 (bank calculators agree)
    assert r.emi(500_000, 12, 36) == 16_607


def test_rate_bands():
    assert r.interest_rate(820) == 10.5
    assert r.interest_rate(760) == 11.5
    assert r.interest_rate(705) == 13.0


@pytest.mark.parametrize("value,text", [(500, "₹500"), (150_000, "₹1,50,000"), (12_50_000, "₹12,50,000")])
def test_indian_grouping(value, text):
    assert r.inr(value) == text


def test_low_score_is_rejected():
    d = r.evaluate(amount=100_000, tenure=24, score=690, limit=500_000)
    assert d.status == "REJECTED" and "below the minimum" in d.reasons[0]


def test_within_limit_is_approved_instantly():
    d = r.evaluate(amount=300_000, tenure=36, score=780, limit=500_000)
    assert d.status == "APPROVED" and d.emi == r.emi(300_000, 11.5, 36)


def test_up_to_twice_the_limit_needs_salary():
    d = r.evaluate(amount=800_000, tenure=36, score=780, limit=500_000)
    assert d.status == "NEEDS_SALARY"


def test_salary_decides_between_limit_and_twice_limit():
    ok = r.evaluate(amount=800_000, tenure=60, score=780, limit=500_000, monthly_salary=80_000)
    assert ok.status == "APPROVED"
    tight = r.evaluate(amount=800_000, tenure=12, score=780, limit=500_000, monthly_salary=60_000)
    assert tight.status == "REJECTED"
    # the counter-offer must itself fit the 50% rule
    assert r.emi(tight.counter_offer, tight.rate, 12) <= 30_000


def test_over_twice_the_limit_offers_the_ceiling():
    d = r.evaluate(amount=1_200_000, tenure=36, score=780, limit=500_000)
    assert d.status == "REJECTED" and d.counter_offer == 1_000_000
