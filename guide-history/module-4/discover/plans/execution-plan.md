# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function body. The signature and docstring stay as-is. Add the logic to:
- Parse the expense_date string to a date object
- Check FIN-001: look up the meal limit for the grade, compare the amount
- Check FIN-003: calculate the age in days, compare to max_age_days
- Check FIN-008: build a set of normalized (vendor, date) pairs from earlier_claims, check if current claim is in the set
- Return the decision dict with decision, decided_by, and checks

No other application files change.

## Tests to Write

No new tests are required. The existing test suite in `tests/test_module4.py` (11 tests, locked) already covers:
- Each rule individually (at limit, over limit, deadline edge cases, duplicate matching with case/space normalization)
- Rule combinations (duplicate wins over deadline)
- Decision structure (checks list with actual values)

If I want to add extra tests for edge cases (e.g., empty earlier_claims, future expense date), I'll create `tests/test_module4_extra.py`, but the module is done when the locked tests pass.

## Tests to Run

After implementing `decide_claim()`:
1. `uv run pytest tests/test_module4.py` - all 11 tests pass
2. `uv run pytest` - all tests including earlier modules pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` - shows "Approved automatically (AUTO-001)"
4. `uv run check.py` - all linting and type checks pass

## What We Will Not Do

- Change the locked test file `tests/test_module4.py`
- Change the given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Add extra validation beyond the three rules (the desk's guardrails in `claim_decision.py` already handle category checks and order-phrase detection)
- Add logging, database writes, or any side effects to `decide_claim()` (it's a pure function)
- Optimize for performance (the duplicate check using a set is already O(1) lookup)

## Implementation Strategy

The function will:
1. **Initialize the checks list** as an empty list
2. **Check FIN-001** (meal limit):
   - Look up `rules["meal_limit"].get(grade)` for the limit
   - If no limit found (None), mark check as failed, return manager_review
   - If amount > limit, mark check as failed, return manager_review
   - Otherwise mark check as passed
3. **Check FIN-003** (deadline):
   - Parse expense_date string (YYYY-MM-DD) to a date using `date.fromisoformat()`
   - Calculate age: `(today - expense_date).days`
   - If age > max_age_days, mark check as failed, return refused with FIN-003
   - Otherwise mark check as passed
4. **Check FIN-008** (duplicate):
   - Build a set of `(normalized_vendor, expense_date)` from earlier_claims
   - Normalize vendor: `" ".join(vendor.lower().split())`
   - Check if `(normalized_current_vendor, expense_date)` is in the set
   - If yes, mark check as failed, return refused with FIN-008
   - Otherwise mark check as passed
5. **Return approved** if all three checks passed, with decided_by="AUTO-001"

This is one unit of work (one function implementation), tested with the existing test suite.
