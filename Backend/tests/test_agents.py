import pytest

from agents import sales_agent as s
from agents import verification_agent as v
from mock_apis.credit_bureau import fetch_score


@pytest.mark.parametrize("text,amount", [
    ("5 lakh", 500_000), ("2.5L", 250_000), ("Rs 3,00,000", 300_000), ("80k", 80_000),
    ("₹1 lakh", 100_000), ("I need 150000 please", 150_000), ("1 crore", 10_000_000),
])
def test_amounts_people_type(text, amount):
    assert s.parse_amount(text) == amount


@pytest.mark.parametrize("text,months", [("3 years", 36), ("36 months", 36), ("2", 24), ("24", 24), ("1.5 years", 18)])
def test_tenures_people_type(text, months):
    assert s.parse_tenure(text) == months


def test_limits_on_amount_and_tenure():
    assert s.check_amount(10_000) and s.check_amount(5_000_000) and s.check_amount(None)
    assert s.check_amount(200_000) is None
    assert s.check_tenure(6) and s.check_tenure(72) and s.check_tenure(36) is None


@pytest.mark.parametrize("raw,ok", [("9876543210", True), ("+91 98765 43210", True), ("09876543210", True),
                                    ("1234567890", False), ("98765", False)])
def test_phone(raw, ok):
    assert v.valid_phone(v.normalise_phone(raw)) is ok


def test_pan():
    assert v.valid_pan(v.normalise_pan("abcde 1234f"))
    assert not v.valid_pan("ABCD12345F")


def test_bureau_is_repeatable():
    assert fetch_score("ZZZZZ9999Z") == fetch_score("ZZZZZ9999Z")
    assert 600 <= fetch_score("QWERT1234Y") <= 850
