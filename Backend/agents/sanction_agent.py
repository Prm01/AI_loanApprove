from services.pdf_generator import create_pdf

def generate_sanction(decision, customer_name):
    return create_pdf(customer_name)
