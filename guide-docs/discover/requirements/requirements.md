# Module 4 Requirements: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules applied in plain Python code. No AI call, no file access, no database query inside the function: everything needed arrives as arguments, making the decision logic testable, auditable, and immune to prompt injection.

## Functional Requirements

### FR-1: Check the meal limit for the employee's grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the `rules` argument). If the grade is empty or not found in the rule card, send the claim to manager review (we don't know the limit). If the amount is over the limit, send to manager review (not approved).

**Test:** A claim for ₹2,500 by a grade-3 employee passes. A claim for ₹2,501 goes to manager review. A claim by an employee with an empty or unknown grade goes to manager review.

### FR-2: Check the expense is within the deadline (FIN-003)
The expense date must be at most `max_age_days` calendar days old (30 days per the rule card). Calculate the age as `(today - expense_date).days`. If the age is 30 or less, the check passes. If the age is 31 or more, refuse the claim with `decided_by: "FIN-003"`.

**Test:** An expense 30 days old passes. An expense 31 days old is refused. The function converts the `expense_date` string (YYYY-MM-DD) to a `datetime.date` object before comparing with `today`.

### FR-3: Check for duplicate claims (FIN-008)
Refuse the claim if the employee has already filed a claim with the same vendor and expense date. Build a set (or dict) of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once, then check if the current claim's pair is in that set. Normalize vendors by converting to lowercase and collapsing runs of spaces to a single space (e.g., "Cafe  Aroma " becomes "cafe aroma"). If the pair is in the set, refuse with `decided_by: "FIN-008"`.

**Test:** A claim for "Cafe  Aroma" on 2026-12-07 is refused if an earlier claim has "CAFE AROMA" on the same date. The same vendor on a different date is not a duplicate.

### FR-4: Return the decision structure
Return a dict with three keys:
- `decision`: "approved" (all three checks pass), "refused" (FIN-003 or FIN-008), or "manager_review" (FIN-001 fails or any ambiguous case).
- `decided_by`: "AUTO-001" (approved), "FIN-003" or "FIN-008" (refused), or "" (manager review).
- `checks`: a list of three dicts, one per rule in order, each with `rule_id`, `name`, `checked` (a string showing what was compared with actual values), and `passed` (boolean).

**Test:** Every result includes all three checks. The `checked` field shows the actual amounts, dates, and vendors compared, e.g., "₹2,500 against limit ₹2,500 for grade 3".

## Guardrails: What Must Never Happen

### GR-1: Never approve a claim that fails any of the three rules
If the amount is over the limit, the expense is too old, or it's a duplicate, the claim must not reach `decision: "approved"`. Over-limit and unknown-grade cases go to manager review. Late and duplicate cases are refused.

**How enforced:** Check all three rules in order. If FIN-001 fails (over limit or no limit known), return manager review immediately. If FIN-003 fails (too old), return refused with FIN-003. If FIN-008 fails (duplicate), return refused with FIN-008. Only if all three pass do we return approved.

### GR-2: Never make a decision based on AI output or external data
The function must be pure: given the same arguments, it always returns the same result. No calls to Gemini, no file reads, no database queries, no system clock.

**How enforced:** All inputs arrive as function arguments. The rule card, employee grade, earlier claims, and current date are passed in by the caller (`claim_decision.py`). The function does only arithmetic, string comparison, and date calculation.

### GR-3: Never silently ignore a rule or return an unexpected decision value
All three rules must be checked and recorded in the `checks` list. The `decision` field must be one of the three allowed values: "approved", "refused", or "manager_review".

**How enforced:** The function checks FIN-001, FIN-003, and FIN-008 in that order, appending each check to the list as it goes. The decision logic covers all cases: if all pass, approved; if FIN-003 or FIN-008 fails, refused; otherwise, manager review.

## How Requirements Are Tested

1. **Unit tests in `tests/test_module4.py`** cover each rule individually (at the limit, one over, deadline edge cases, duplicates with different normalization) and combinations (duplicate wins over deadline). The tests are locked: we don't change them, we make our code pass them.

2. **Integration test with a real receipt:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` calls `decide_claim()` through `claim_decision.py` and expects "Approved automatically (AUTO-001)".

3. **Linting and type checks:** `uv run check.py` confirms the code has no style issues, type errors, or unused imports.

4. **Regression tests:** `uv run pytest` runs every test from earlier modules to confirm we haven't broken existing functionality.
