"""HTTP API for the loan assistant.

    POST /chat                       one conversation turn
    GET  /applications/{id}          an application with its decision and audit trail
    GET  /sanction/{id}              the sanction letter PDF
    GET  /health
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import config
import orchestrator
from services import db

app = FastAPI(title="AI Loan Approval Assistant", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field("", max_length=500)
    session_id: str = Field(..., min_length=6, max_length=64)


@app.post("/chat")
def chat(req: ChatRequest):
    return orchestrator.handle(req.session_id, req.message)


@app.get("/applications/{app_id}")
def get_application(app_id: str):
    application = db.get_application(app_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    return application


@app.get("/sanction/{app_id}")
def sanction_letter(app_id: str):
    application = db.get_application(app_id)
    if application is None or not application.get("letter_file"):
        raise HTTPException(404, "No sanction letter for this application")
    path = config.LETTERS_DIR / application["letter_file"]
    if not path.exists():
        raise HTTPException(404, "Letter file is missing")
    return FileResponse(path, media_type="application/pdf", filename=f"sanction-letter-{app_id}.pdf")


@app.get("/health")
def health():
    return {"ok": True}
