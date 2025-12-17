# mock_apis/credit_bureau.py
import random

def fetch_score():
    return random.randint(650, 900)
