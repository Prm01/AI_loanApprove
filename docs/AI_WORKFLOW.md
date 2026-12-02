# How this repo is built with AI coding tools

This project was rebuilt with Claude as a coding agent. The setup in this repo keeps it fast and safe.

| Piece | File | What it does |
| --- | --- | --- |
| Project instructions | [`CLAUDE.md`](../CLAUDE.md) | Commands, architecture and the rules the agent must follow (policy in one file, tests for every rule, masked PAN, no real lender names) |
| Custom commands | [`.claude/commands/`](../.claude/commands) | `/verify` runs tests, lint and build; `/new-rule` adds a credit rule with tests and docs; `/ui-check` screenshots the UI at desktop and phone width |
| Hook | [`.claude/settings.json`](../.claude/settings.json) | After any edit to a backend Python file, runs the test suite and shows the result to the agent |
| Permissions | [`.claude/settings.json`](../.claude/settings.json) | Tests, lint and build run without asking; reading `.env` and `git push` are blocked |
| MCP server | [`.mcp.json`](../.mcp.json) | Playwright browser, so the agent can open the app, click through a loan and take screenshots |
| CI | [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) | The same checks run on GitHub for every push |

## The loop

1. **Plan:** for changes across agents, Plan Mode lists files and tests first; I approve or adjust.
2. **Build:** the agent edits code; the hook re-runs the 37 tests after each backend edit.
3. **Check:** `/verify` for tests, lint and build; `/ui-check` for screenshots at 1280px and 390px.
4. **Review and ship:** I read the diff, commit, push; GitHub Actions runs the same checks.

![The UI the agent checks at desktop width](approved-with-salary.png)
