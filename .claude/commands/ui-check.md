---
description: Screenshot the app at desktop and phone width and review it
---
Start the API (`cd Backend && uvicorn main:app`) and the front end (`cd frontend/frontend && npm run dev`).
Using the Playwright MCP server:

1. Open http://localhost:5173 at 1280x820 and at 390x844.
2. Go through one approval: name "Diya", "5 lakh", "5 years", mobile 9123456780, salary 90000.
3. Screenshot both sizes after the decision card appears.
4. Report anything that overflows, overlaps, is cut off or has low contrast, and fix it.
