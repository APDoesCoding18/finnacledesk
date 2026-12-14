# Module 4: Code Generation Plan

## Steps

### 1. Set up the checks list and helper for formatting rupees
- [x] Initialize an empty `checks` list at the start of the function
- [x] Define a helper function `_rupees(amount)` to format amounts like "₹2,500" or "₹2,500.50"

### 2. Parse the expense date string to a date object
- [x] Convert `claim["expense_date"]` (YYYY-MM-DD string) to a `date` object using `date.fromisoformat()`
- [x] Store in a variable `expense_date_obj` for comparison

### 3. Implement FIN-001: Check the meal limit by grade
- [x] Look up the limit: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If `limit is None` (no limit for this grade):
  - [x] Append a check with `rule_id: "FIN-001"`, `name: "Meal limit by grade"`, `checked: "grade <grade>: no limit found"`, `passed: False`
  - [x] Return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] If `claim["amount"] > limit`:
  - [x] Append a check with `checked: "<formatted_amount> against limit <formatted_limit> for grade <grade>"`, `passed: False`
  - [x] Return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] Otherwise append a check with `passed: True` and the same `checked` string

### 4. Implement FIN-003: Check the 30-day deadline
- [x] Calculate age: `age_days = (today - expense_date_obj).days`
- [x] If `age_days > rules["max_age_days"]`:
  - [x] Append a check with `rule_id: "FIN-003"`, `name: "Expense within deadline"`, `checked: "<age_days> days old, deadline is <max_age_days> days"`, `passed: False`
  - [x] Return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Otherwise append a check with `passed: True` and the same `checked` string

### 5. Implement FIN-008: Check for duplicate claims
- [x] Define a helper to normalize vendor names: `normalize_vendor(v)` returns `" ".join(v.lower().split())`
- [x] Build a set of earlier (vendor, date) pairs: `earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] Normalize the current claim's vendor: `current_vendor_norm = normalize_vendor(claim["vendor"])`
- [x] Create the current pair: `current_pair = (current_vendor_norm, claim["expense_date"])`
- [x] If `current_pair in earlier_set`:
  - [x] Append a check with `rule_id: "FIN-008"`, `name: "Not a duplicate"`, `checked: "vendor \"<vendor>\" on <expense_date>: found in earlier claims"`, `passed: False`
  - [x] Return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Otherwise append a check with `passed: True`, `checked: "vendor \"<vendor>\" on <expense_date>: not in earlier claims"`

### 6. Return approved if all three checks passed
- [x] Return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### 7. Run the locked tests
- [x] Run `uv run pytest tests/test_module4.py -v` and confirm all 11 tests pass

### 8. Run the full test suite
- [x] Run `uv run pytest` and confirm all tests from earlier modules still pass

### 9. Test with the real receipt (RC-14)
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to upload the receipt
- [x] Run `uv run ask.py "Yes, file it" --as E012` to confirm and file it
- [x] Verify the response shows "Approved automatically (AUTO-001)"

### 10. Run linting and type checks
- [x] Run `uv run check.py` and confirm all checks pass
