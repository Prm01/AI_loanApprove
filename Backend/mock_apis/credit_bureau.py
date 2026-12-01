"""Mock credit bureau.

Scores are fixed per PAN so the same applicant always gets the same answer
(the old version returned a random number on every call, which made decisions unrepeatable).
"""
import hashlib

# Known scores for the demo CRM customers, chosen so every decision path can be tried
KNOWN_SCORES = {
    "ABCPS1234K": 812,  # Aarav: excellent
    "BXYPP5678L": 768,  # Diya: good
    "CDEPV9012M": 655,  # Rohan: below the cut-off, always rejected
    "DFGPR3456N": 845,  # Ishita: excellent
    "EHJPS7890P": 721,  # Kabir: fair
    "FKLPI2345Q": 790,  # Meera: good
    "GMNPN6789R": 702,  # Arjun: just above the cut-off
    "HPQPK1357S": 688,  # Sara: just below the cut-off
}


def fetch_score(pan: str) -> int:
    """Credit score on the 300-900 scale. Unknown PANs get a stable score between 600 and 850."""
    pan = pan.upper()
    if pan in KNOWN_SCORES:
        return KNOWN_SCORES[pan]
    digest = int(hashlib.sha256(pan.encode()).hexdigest(), 16)
    return 600 + digest % 251
