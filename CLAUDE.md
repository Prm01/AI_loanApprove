# Working on this repo with Claude Code

AI loan approval assistant: FastAPI backend (`Backend/`) and React front end (`frontend/frontend/`).
A master agent (`Backend/orchestrator.py`) hands each step to the sales, verification,
underwriting and sanction agents in `Backend/agents/`.

## Commands
- Backend tests: `cd Backend && pytest -q`
- Run the API: `cd Backend && uvicorn main:app --reload`
- Front end: `cd frontend/frontend && npm run dev`, `npm run lint`, `npm run build`
- Full check before any commit: `/verify`

## Rules
- Every credit-policy number lives in `Backend/services/rules_engine.py`. Never hard-code limits in agents.
- Any change to a rule needs a test in `Backend/tests/test_rules.py` and, if the conversation changes,
  a flow test in `Backend/tests/test_chat_flows.py`. Use `/new-rule` for this.
- Decisions must keep their `reasons` list: every approval or rejection explains itself.
- Mask PAN everywhere it is shown (first 2 and last letter only). Never log full PAN or salary.
- The lender, CRM and credit bureau are mock data. Never use a real bank's name or branding.
- UI changes: check the page at 1280px and 390px wide (use the Playwright MCP server) and keep
  keyboard focus visible.
- Small commits with plain messages saying what changed and why.

## Plan first
For anything touching more than one agent, use Plan Mode: list the files to change and the tests to add,
then wait for approval before editing.
