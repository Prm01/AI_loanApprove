from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from services.pdf_generator import create_pdf
from mock_apis.credit_bureau import fetch_score

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # frontend URL
    allow_methods=["*"],
    allow_headers=["*"]
)

# Memory store per session
memory = {}

class ChatRequest(BaseModel):
    message: str
    session_id: str

def is_eligible(score):
    return score >= 700

@app.post("/chat")
def chat(req: ChatRequest):
    session = memory.setdefault(req.session_id, {})

    # Step 0: Start conversation
    if "started" not in session:
        session["started"] = True
        return {"reply": "Hi! I’m your AI loan assistant. Let’s get started. What is your full name?"}

    # Step 1: Get full name
    if "full_name" not in session:
        session["full_name"] = req.message.strip()
        return {"reply": f"Nice to meet you {session['full_name']}! How much loan do you need?"}

    # Step 2: Loan amount
    if "amount" not in session:
        try:
            session["amount"] = int(req.message.strip())
        except ValueError:
            return {"reply": "Please enter a valid number for the loan amount."}
        return {"reply": "Great! Now please enter your phone number."}

    # Step 3: Phone number
    if "phone" not in session:
        session["phone"] = req.message.strip()
        return {"reply": "Please enter your address."}

    # Step 4: Address & process loan
    if "address" not in session:
        session["address"] = req.message.strip()

        credit_score = fetch_score()
        approved = is_eligible(credit_score)

        if approved:
            # Generate detailed PDF
            pdf_file = create_pdf(
                name=session["full_name"],
                amount=session["amount"],
                phone=session["phone"],
                address=session["address"],
                credit_score=credit_score
            )
            reply = (
                f"✅ Loan Approved!\n"
                f"Credit Score: {credit_score}\n"
                f"Sanction letter ready: {pdf_file}"
            )
        else:
            reply = f"❌ Loan Rejected. Credit Score: {credit_score} is below eligibility."

        # Clear session memory
        memory.pop(req.session_id, None)
        return {"reply": reply}

    return {"reply": "Hello! I can help you apply for a loan."}
