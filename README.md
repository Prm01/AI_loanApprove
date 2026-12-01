# AI Loan Approval Assistant

A chat assistant that takes a personal-loan request from "I need 5 lakh" to a decision and a sanction letter in about two minutes. A master agent runs the conversation and hands each step to a worker agent: **Sales**, **Verification**, **Underwriting** and **Sanction**. Built for the EY Hackathon (reached Round 2).

![Approved after a salary check](docs/approved-with-salary.png)

## How a request flows

```mermaid
flowchart LR
    U([Customer]) <--> M[Master agent<br/>orchestrator.py]
    M --> S[Sales agent<br/>amount, tenure]
    M --> V[Verification agent<br/>mobile, PAN, KYC]
    V --> CRM[(Mock CRM)]
    M --> W[Underwriting agent<br/>score, limit, EMI]
    W --> CB[(Mock credit bureau)]
    W --> R[rules_engine.py]
    M --> X[Sanction agent<br/>PDF letter]
    M --> DB[(SQLite:<br/>applications, audit_events)]
```

## Credit policy

All numbers live in [`Backend/services/rules_engine.py`](Backend/services/rules_engine.py).

| Check | Rule | Result |
| --- | --- | --- |
| Credit score | Below 700 | Rejected |
| Amount within the pre-approved limit | | Approved at once |
| Amount up to 2x the limit | EMI must be at most 50% of monthly take-home salary | Approved, or a smaller counter-offer |
| Amount over 2x the limit | | Counter-offer of 2x the limit |

Interest rate by score: 800 and above 10.5%, 750–799 11.5%, 700–749 13%. EMI uses the standard formula P·r·(1+r)ⁿ / ((1+r)ⁿ − 1). Customers not in the CRM get a limit from their score: ₹3 lakh at 800+, ₹2 lakh at 750+, otherwise ₹1 lakh.

Every decision carries its reasons, and every agent step is written to the `audit_events` table, so `GET /applications/{id}` shows exactly why a loan was approved or rejected.

## Run it

Backend (Python 3.10+):

```bash
cd Backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Front end (Node 18+), in a second terminal:

```bash
cd frontend/frontend
npm install
npm run dev
```

Open http://localhost:5173. No database server is needed: SQLite and the sanction letters are written to `Backend/data/`.

### Demo customers

| Mobile | Customer | What happens |
| --- | --- | --- |
| 9876543210 | Aarav, score 812, limit ₹5 lakh | Up to ₹5 lakh approved at once |
| 9123456780 | Diya, score 768, limit ₹3 lakh | ₹3–6 lakh asks for salary, then decides |
| 9700011122 | Kabir, score 721, limit ₹1.5 lakh | ₹5 lakh gets a counter-offer of ₹3 lakh |
| 9988776655 | Rohan, score 655 | Rejected: score below 700 |

Any other valid mobile number is a new customer: the assistant asks for a PAN, and the mock bureau gives that PAN a fixed score.

## API

| Method | Path | Returns |
| --- | --- | --- |
| POST | `/chat` | `{reply, stage, agent, quick_replies, decision}` for one turn. Body: `{message, session_id}` |
| GET | `/applications/{id}` | The application, its decision reasons and the audit trail |
| GET | `/sanction/{id}` | The sanction letter PDF (approved loans only) |
| GET | `/health` | `{ok: true}` |

Interactive docs: http://127.0.0.1:8000/docs

## Tests

```bash
cd Backend
pytest -q
```

37 tests cover the EMI formula, rate bands, the policy rules, how amounts and tenures are typed ("2.5L", "3 years"), phone and PAN checks, and whole conversations for every decision path, including downloading the letter. GitHub Actions runs them, plus the front-end lint and build, on every push.

## Project layout

```
Backend/
  main.py               HTTP API
  orchestrator.py       master agent: conversation state and hand-offs
  agents/               sales, verification, underwriting, sanction
  services/             rules_engine.py (policy), db.py (SQLite), pdf_generator.py
  mock_apis/            crm.py, credit_bureau.py
  tests/
frontend/frontend/      React chat UI (Vite)
```

## Settings

| Variable | Default |
| --- | --- |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` |
| `LOAN_DB_PATH` | `Backend/data/loans.db` |
| `LOAN_LETTERS_DIR` | `Backend/data/letters` |
| `VITE_API_URL` (front end) | `http://127.0.0.1:8000` |

The CRM, credit bureau and lender are mock data. Letters are marked as demo documents.
