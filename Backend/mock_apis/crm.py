"""Mock CRM: existing customers with KYC already done and a pre-approved personal-loan limit.

Phone numbers are made up. Use them to try the different paths in the demo.
"""

CUSTOMERS = {
    "9876543210": {"name": "Aarav Sharma", "city": "Mumbai", "pan": "ABCPS1234K", "pre_approved_limit": 500_000},
    "9123456780": {"name": "Diya Patel", "city": "Ahmedabad", "pan": "BXYPP5678L", "pre_approved_limit": 300_000},
    "9988776655": {"name": "Rohan Verma", "city": "Delhi", "pan": "CDEPV9012M", "pre_approved_limit": 200_000},
    "9811122233": {"name": "Ishita Rao", "city": "Bengaluru", "pan": "DFGPR3456N", "pre_approved_limit": 800_000},
    "9700011122": {"name": "Kabir Singh", "city": "Chandigarh", "pan": "EHJPS7890P", "pre_approved_limit": 150_000},
    "9600033344": {"name": "Meera Iyer", "city": "Chennai", "pan": "FKLPI2345Q", "pre_approved_limit": 400_000},
    "9500055566": {"name": "Arjun Nair", "city": "Kochi", "pan": "GMNPN6789R", "pre_approved_limit": 250_000},
    "9400077788": {"name": "Sara Khan", "city": "Hyderabad", "pan": "HPQPK1357S", "pre_approved_limit": 600_000},
}


def lookup(phone: str):
    """Return the customer record for a phone number, or None for a new customer."""
    record = CUSTOMERS.get(phone)
    return dict(record, phone=phone) if record else None
