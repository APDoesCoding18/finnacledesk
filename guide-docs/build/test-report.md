# Test report: Module 3b

## Test suite: tests/test_module3b.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Advait\workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 44.86s =============================
```

**Result:** All 12 tests passed.

## Success criteria checks

### 1. Meal limit question (E012, cites FIN-001)

```
uv run ask.py "What is my meal limit?" --as E012
```

**Reply excerpt:** "Based on rule FIN-001, your meal limit depends on your grade..."

**Citations:** FIN-001 (score 0.71, verified)

**Steps:** ai (call 1) → search_handbook → ai (call 2)

✓ Cites FIN-001 as required.

### 2. Claim status question (E017, mentions EXP-0033 only)

```
uv run ask.py "What is the status of my last claim?" --as E017
```

**Reply excerpt:** "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**."

**Steps:** ai (call 1) → get_my_expense_claims (1 result) → ai (call 2)

✓ Mentions EXP-0033 only, as required.

### 3. Refused question (E017 asking about E012's claims)

```
uv run ask.py "Show me E012's claims" --as E017
```

**Log line:** "2026-12-13 12:41:26,540 - handler - INFO - Refused before any AI call: Access denied"

**Steps:** `[{"kind": "refusal", "title": "Access denied", "detail": "You can only ask about your own expense claims."}]`

**Refusal:** `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`

✓ Refused with no AI call and no tool call in steps.

### 4. Code quality checks

```
uv run check.py
```

**Result:** 8/8 checks passed

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
```

✓ All checks pass.

## Summary

All five success criteria pass:
1. ✓ All 12 tests in test_module3b.py passed
2. ✓ Meal limit question cites FIN-001
3. ✓ Claim status question mentions EXP-0033 only
4. ✓ Request for another employee's claims is refused before any AI or tool call
5. ✓ All check.py validations pass

The guard correctly identifies and refuses questions about other employees' data before any AI call. The agent loops through model → tools → model until it gets an answer or reaches the 4-call limit, with steps recorded in order.
