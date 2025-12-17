from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def create_pdf(name="Customer", amount=0, phone="", address="", credit_score=0):
    file = "sanction.pdf"
    c = canvas.Canvas(file, pagesize=A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, f"Loan Sanction Letter")
    c.setFont("Helvetica", 12)

    c.drawString(100, 760, f"Customer Name: {name}")
    c.drawString(100, 740, f"Loan Amount: ₹{amount}")
    c.drawString(100, 720, f"Phone: {phone}")
    c.drawString(100, 700, f"Address: {address}")
    c.drawString(100, 680, f"Credit Score: {credit_score}")
    c.drawString(100, 660, "Status: APPROVED")

    c.drawString(100, 620, "Thank you for choosing our services!")
    c.save()
    return file
