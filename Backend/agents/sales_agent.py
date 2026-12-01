"""Sales agent: understands what the customer asks for, in the words people actually type."""
import re

from services.rules_engine import MAX_AMOUNT, MAX_TENURE, MIN_AMOUNT, MIN_TENURE

_UNITS = {"k": 1_000, "thousand": 1_000, "l": 100_000, "lac": 100_000, "lakh": 100_000, "lakhs": 100_000,
          "lacs": 100_000, "cr": 10_000_000, "crore": 10_000_000}


def parse_amount(text: str) -> int | None:
    """'5 lakh', '2.5L', 'Rs 3,00,000', '80k', '₹150000' -> rupees. None if no amount found."""
    t = text.lower().replace(",", "").replace("₹", " ").replace("rs.", " ").replace("rs", " ").replace("inr", " ")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(k|thousand|lakhs?|lacs?|l|crore|cr)?\b", t)
    if not m:
        return None
    value = float(m.group(1)) * _UNITS.get(m.group(2) or "", 1)
    return int(round(value))


def parse_tenure(text: str) -> int | None:
    """'3 years', '36 months', '24', '2 yrs' -> months. A bare number up to 5 is read as years."""
    t = text.lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(years?|yrs?|y|months?|mos?|m)?\b", t)
    if not m:
        return None
    n = float(m.group(1))
    unit = m.group(2) or ""
    if unit.startswith("y") or (not unit and n <= 5):
        return int(round(n * 12))
    return int(round(n))


def check_amount(amount: int | None) -> str | None:
    if amount is None:
        return "I couldn't find an amount there. Try something like “3 lakh” or “250000”."
    if amount < MIN_AMOUNT:
        return f"The smallest loan we offer is ₹{MIN_AMOUNT:,}. How much would you like?"
    if amount > MAX_AMOUNT:
        return "The largest personal loan we offer is ₹40 lakh. How much would you like?"
    return None


def check_tenure(months: int | None) -> str | None:
    if months is None or not MIN_TENURE <= months <= MAX_TENURE:
        return f"Tenure must be between {MIN_TENURE} and {MAX_TENURE} months (1 to 5 years). For how long?"
    return None


def wants_to_restart(text: str) -> bool:
    return text.strip().lower() in {"restart", "start over", "new application", "reset"}
