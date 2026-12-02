---
description: Add or change a credit-policy rule with tests
argument-hint: <describe the rule>
---
Add this credit-policy rule: $ARGUMENTS

1. Put every number in `Backend/services/rules_engine.py` as a named constant.
2. Make `evaluate()` return a clear reason string for the new rule.
3. Add tests in `Backend/tests/test_rules.py` for: just inside the rule, just outside it, and the reason text.
4. If the chat flow changes, add a test in `Backend/tests/test_chat_flows.py`.
5. Update the Credit policy table in `README.md`.
6. Run `/verify`.
