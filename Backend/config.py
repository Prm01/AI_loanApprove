"""Settings, read from environment variables with safe local defaults."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# SQLite file that keeps every application and its audit trail
DB_PATH = Path(os.getenv("LOAN_DB_PATH", BASE_DIR / "data" / "loans.db"))

# Where sanction letters are written
LETTERS_DIR = Path(os.getenv("LOAN_LETTERS_DIR", BASE_DIR / "data" / "letters"))

# Comma-separated list of front-end origins allowed to call the API
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if o.strip()
]

LENDER_NAME = os.getenv("LENDER_NAME", "Demo Finance Ltd (fictional lender)")
