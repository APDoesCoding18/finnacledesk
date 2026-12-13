# Module 4: Requirement Verification Questions

## Questions

### 1. How should we handle expense dates that are in the future?
**A.** Treat them as past the deadline (refused by FIN-003)  
**B.** Pass them (future date means zero days old)  
**C.** Send to manager review (unusual case)  
**D.** Other (please describe)

**Recommended:** C — A future date is unusual and might be a data entry error, so a person should check it.

**Reason:** Future dates are outside normal business logic and could indicate either an error or a pre-paid expense that needs special handling.

[Answer]: D- Today (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003.

---

### 2. When comparing vendors for duplicates, should we strip all whitespace from the vendor name?
**A.** Strip leading and trailing spaces only ("Cafe  Aroma " becomes "Cafe  Aroma")  
**B.** Collapse all runs of spaces to one space ("Cafe  Aroma" becomes "Cafe Aroma")  
**C.** Remove all spaces completely ("Cafe Aroma" becomes "CafeAroma")  
**D.** Other (please describe)

**Recommended:** B — This is the most common approach: leading/trailing spaces are removed and multiple spaces inside are collapsed to one, then we compare case-insensitively.

**Reason:** Handles typos like extra spaces while keeping the words separate for readability.

[Answer]: B

---

### 3. If the grade field is present but contains an invalid value (like "X" or "10"), should we:
**A.** Treat it the same as an empty grade (no known limit, go to manager)  
**B.** Refuse the claim with a specific error  
**C.** Try to look up the limit anyway and send to manager if not found  
**D.** Other (please describe)

**Recommended:** A — Treat any grade not in the rule card the same as an empty grade: send to manager review because we don't know the limit.

**Reason:** Keeps the logic simple and consistent: if there's no limit for the grade, a person decides.

[Answer]: A

---

### 4. When a claim passes FIN-001 and FIN-003 but no earlier claims exist, should we still create an empty set for the duplicate check?
**A.** Yes, build an empty set and check against it (the check passes)  
**B.** Skip the duplicate check if earlier_claims is empty  
**C.** Other (please describe)

**Recommended:** A — Always run all three checks in order, even if earlier_claims is empty. The duplicate check passes (not in an empty set), and the checks list shows all three rules were applied.

**Reason:** Consistent structure in the result: every claim gets all three checks, making the audit trail complete.

[Answer]: A

---

### 5. Should the checks list show the actual values compared, or a description?
**A.** Show actual values: "₹2,500 against limit ₹2,500 for grade 3"  
**B.** Show a description: "Amount within meal limit for grade 3"  
**C.** Show both: "Amount ₹2,500 within meal limit ₹2,500 for grade 3"  
**D.** Other (please describe)

**Recommended:** A or C — Include the actual numbers so the employee and the manager can verify the calculation without looking up the rule card.

**Reason:** Transparency: anyone reading the decision can see exactly what was compared.

[Answer]: C

---

### 6. When the deadline check compares dates, should we include time-of-day, or only the calendar date?
**A.** Only the calendar date (expense_date is YYYY-MM-DD, today is a date object)  
**B.** Include time-of-day  
**C.** Other (please describe)

**Recommended:** A — The docstring says compare as `datetime.date`, and the rule card says "calendar_days", so we count whole days only.

**Reason:** Matches the data: `expense_date` is a string in YYYY-MM-DD format, and `today` is a `date` object, not a `datetime`.

[Answer]: A

---

## Assumptions

1. **The three rules are checked in order:** FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate), as stated in the docstring.

2. **The first failure determines the outcome:** If a claim fails multiple rules, the first failed rule in order determines `decided_by`. For example, a claim that is both over the limit and a duplicate goes to manager review (over limit fails first), not refusal.

3. **"Passes all three" means AUTO-001:** Only if FIN-001, FIN-003, and FIN-008 all pass does the claim get `decision: "approved", decided_by: "AUTO-001"`.

4. **Vendor comparison is case-insensitive and space-normalized:** We'll normalize vendor names to lowercase with collapsed spaces before comparing for duplicates.

5. **Date comparison subtracts expense_date from today:** A claim is `max_age_days` old on the last day it passes. For example, with `max_age_days: 30`, an expense 30 days old passes, 31 days old fails.

6. **The checks list always has three entries:** One for each rule, in order, showing what was compared and whether it passed.

7. **We only change `claim_rules.py`:** The given files (`claim_decision.py`, `tests/test_module4.py`, etc.) are not modified.
