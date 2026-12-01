"""Sanction letter PDF, one file per application."""
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import config


def _rupees(value) -> str:
    # The built-in PDF fonts have no rupee sign, so the letter writes "Rs"
    from services.rules_engine import inr
    return inr(value).replace("₹", "Rs ")


def create_sanction_letter(app: dict) -> str:
    config.LETTERS_DIR.mkdir(parents=True, exist_ok=True)
    file_name = f"sanction-{app['id']}.pdf"
    path = config.LETTERS_DIR / file_name

    styles = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=styles["Title"], alignment=0, textColor=colors.HexColor("#0b3d6b"), spaceAfter=2)
    small = ParagraphStyle("s", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#555555"))
    body = ParagraphStyle("b", parent=styles["Normal"], fontSize=10.5, leading=15)

    total = app["emi"] * app["tenure_months"]
    rows = [
        ["Borrower", app["name"]],
        ["Mobile", app["phone"]],
        ["PAN", app["pan"][:2] + "XXX" + app["pan"][5:9] + "X"],
        ["Loan amount", _rupees(app["amount"])],
        ["Tenure", f"{app['tenure_months']} months"],
        ["Interest rate", f"{app['interest_rate']}% a year (fixed)"],
        ["Monthly EMI", _rupees(app["emi"])],
        ["Total repayable", _rupees(total)],
        ["Credit score", str(app["credit_score"])],
    ]
    table = Table(rows, colWidths=[45 * mm, 110 * mm])
    table.setStyle(TableStyle([
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 10),
        ("FONT", (1, 0), (1, -1), "Helvetica", 10),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.HexColor("#f2f6fa"), colors.white]),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#9fb3c8")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=25 * mm, rightMargin=25 * mm,
                            topMargin=22 * mm, bottomMargin=20 * mm, title="Loan sanction letter")
    doc.build([
        Paragraph(config.LENDER_NAME, small),
        Paragraph("Personal Loan Sanction Letter", title),
        Paragraph(f"Reference {app['id']} &nbsp;|&nbsp; {date.today().strftime('%d %b %Y')}", small),
        Spacer(1, 10 * mm),
        Paragraph(f"Dear {app['name']},", body),
        Spacer(1, 3 * mm),
        Paragraph("We are pleased to tell you that your personal loan has been sanctioned on the terms below.", body),
        Spacer(1, 6 * mm),
        table,
        Spacer(1, 8 * mm),
        Paragraph("This sanction is valid for 30 days and subject to the signing of the loan agreement. "
                  "The amount will be paid into your registered bank account after signing.", body),
        Spacer(1, 12 * mm),
        Paragraph("Generated automatically by the AI loan assistant. This is a demo document, not a real offer.", small),
    ])
    return file_name
