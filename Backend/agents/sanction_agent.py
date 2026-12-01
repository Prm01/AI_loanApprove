"""Sanction agent: writes the sanction letter for an approved loan."""
from services.pdf_generator import create_sanction_letter


def generate_sanction(application: dict) -> str:
    """Returns the letter's file name (served by GET /sanction/{application_id})."""
    return create_sanction_letter(application)
