"""Verification agent: checks phone and PAN formats and runs KYC against the CRM."""
import re

from mock_apis import crm

PHONE_RE = re.compile(r"^[6-9]\d{9}$")           # Indian mobile numbers
PAN_RE = re.compile(r"^[A-Z]{5}\d{4}[A-Z]$")      # e.g. ABCDE1234F


def normalise_phone(text: str) -> str:
    digits = re.sub(r"\D", "", text)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits


def valid_phone(phone: str) -> bool:
    return bool(PHONE_RE.match(phone))


def normalise_pan(text: str) -> str:
    return re.sub(r"\s", "", text).upper()


def valid_pan(pan: str) -> bool:
    return bool(PAN_RE.match(pan))


def kyc(phone: str):
    """Existing customer -> their CRM record (KYC already on file). New customer -> None."""
    return crm.lookup(phone)
