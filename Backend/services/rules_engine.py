"""Credit policy: every number the underwriting agent uses lives here, so the policy can be read and changed in one place."""
from dataclasses import dataclass, field

MIN_SCORE = 700                 # below this the loan is rejected
MAX_EMI_TO_SALARY = 0.50        # EMI may take at most half the monthly salary
LIMIT_MULTIPLIER_WITH_SALARY = 2  # with salary proof, up to 2x the pre-approved limit
MIN_AMOUNT = 50_000
MAX_AMOUNT = 4_000_000
MIN_TENURE, MAX_TENURE = 12, 60  # months

# Annual interest rate by credit score band (lowest score in the band, rate %)
RATE_BANDS = [(800, 10.5), (750, 11.5), (MIN_SCORE, 13.0)]


def interest_rate(score: int) -> float:
    for floor, rate in RATE_BANDS:
        if score >= floor:
            return rate
    return RATE_BANDS[-1][1]


def emi(principal: float, annual_rate_pct: float, months: int) -> int:
    """Equated monthly instalment, rounded to the rupee: P r (1+r)^n / ((1+r)^n - 1)."""
    r = annual_rate_pct / 12 / 100
    if r == 0:
        return round(principal / months)
    growth = (1 + r) ** months
    return round(principal * r * growth / (growth - 1))


def max_principal_for_emi(max_emi: float, annual_rate_pct: float, months: int) -> int:
    """Largest loan whose EMI fits under max_emi, rounded down to the nearest 1,000."""
    r = annual_rate_pct / 12 / 100
    growth = (1 + r) ** months
    principal = max_emi * (growth - 1) / (r * growth)
    return int(principal // 1000 * 1000)


def new_customer_limit(score: int) -> int:
    """Pre-approved limit for someone not yet in the CRM, based only on the bureau score."""
    if score >= 800:
        return 300_000
    if score >= 750:
        return 200_000
    return 100_000


@dataclass
class Decision:
    status: str                    # APPROVED | NEEDS_SALARY | REJECTED
    reasons: list = field(default_factory=list)
    rate: float | None = None
    emi: int | None = None
    counter_offer: int | None = None  # a smaller amount we could approve instead


def evaluate(*, amount: int, tenure: int, score: int, limit: int, monthly_salary: int | None = None) -> Decision:
    """Apply the credit policy. Pure function: same inputs, same decision."""
    if score < MIN_SCORE:
        return Decision("REJECTED", [f"Credit score {score} is below the minimum of {MIN_SCORE}."])

    rate = interest_rate(score)
    instalment = emi(amount, rate, tenure)
    reasons = [f"Credit score {score} meets the minimum of {MIN_SCORE}; rate {rate}% a year."]

    if amount <= limit:
        reasons.append(f"Amount is within the pre-approved limit of {inr(limit)}.")
        return Decision("APPROVED", reasons, rate, instalment)

    ceiling = limit * LIMIT_MULTIPLIER_WITH_SALARY
    if amount > ceiling:
        reasons.append(f"Amount is more than {LIMIT_MULTIPLIER_WITH_SALARY}x the pre-approved limit ({inr(ceiling)}).")
        return Decision("REJECTED", reasons, rate, instalment, counter_offer=ceiling)

    if monthly_salary is None:
        reasons.append("Amount is above the pre-approved limit, so salary proof is needed.")
        return Decision("NEEDS_SALARY", reasons, rate, instalment)

    cap = monthly_salary * MAX_EMI_TO_SALARY
    if instalment <= cap:
        reasons.append(f"EMI {inr(instalment)} is within 50% of the monthly salary ({inr(cap)}).")
        return Decision("APPROVED", reasons, rate, instalment)

    best = min(max_principal_for_emi(cap, rate, tenure), ceiling)
    reasons.append(f"EMI {inr(instalment)} is more than 50% of the monthly salary ({inr(cap)}).")
    return Decision("REJECTED", reasons, rate, instalment, counter_offer=best if best >= MIN_AMOUNT else None)


def inr(value: float) -> str:
    """Indian digit grouping: 1250000 -> Rs 12,50,000."""
    n = str(int(round(value)))
    head, tail = n[:-3], n[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return "₹" + ",".join(groups + [tail]) if groups else "₹" + tail
