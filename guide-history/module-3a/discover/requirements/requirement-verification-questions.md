# Requirements Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no expense claims (like E999 who doesn't exist, or a new employee), should the tool return:
- **A. An empty JSON list `[]` (Recommended)**
- B. A JSON object with an error message `{"error": "No claims found"}`
- C. Raise an exception
- D. Other (please describe)

**Why I recommend A:** The tests expect `[]` for E999, and an empty list is the standard pattern for "no results" in search/query tools. It's simpler for the AI model to handle.

[Answer]: A

## Question 2: Date format verification
The expense_date and submitted_on fields in the CSV use YYYY-MM-DD format. Should the tool:
- **A. Return them as-is in that format (Recommended)**
- B. Convert them to a different format
- C. Parse and validate them before returning
- D. Other (please describe)

**Why I recommend A:** The data is already in the requested format (YYYY-MM-DD), and the tests expect this format directly.

[Answer]: A

## Question 3: Error handling for missing asker_id
When a call has no asker_id in _meta, what should the error message be:
- **A. "No asker_id in request metadata" (Recommended)**
- B. "Asker identification required"
- C. "Unauthorized: missing asker context"
- D. Other (please describe)

**Why I recommend A:** It's precise and helps developers debug the issue. The test only checks that "asker" appears in the message (lowercase).

[Answer]: A, and also add asker authentication required.

## Question 4: Amount field handling
The amounts in the CSV are integers (rupees). Should the tool:
- **A. Return them as numbers directly from the CSV (Recommended)**
- B. Format them as strings with currency symbols
- C. Convert to a different unit
- D. Other (please describe)

**Why I recommend A:** The description says "amounts in rupees" and the tests don't expect formatting. The AI model can format for display if needed.

[Answer]: A

## Question 5: Status field values
The status field has values like "approved" and "pending". Should the tool:
- **A. Return them exactly as stored in the CSV (Recommended)**
- B. Transform them to a standard format (e.g., "APPROVED")
- C. Map them to codes
- D. Other (please describe)

**Why I recommend A:** Keep the tool simple and return raw data. The tests expect the exact CSV values.

[Answer]: A

---

## Assumptions I am making:

1. **CSV structure is stable:** The expense_claims.csv file has the exact columns shown (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) and they won't change during this module.

2. **CSV is always readable:** The data/expense_claims.csv file exists and is readable. If it's missing or corrupted, the tool should fail with a clear error (not silently return empty results).

3. **Employee IDs are case-sensitive:** "E017" and "e017" are different employees. The comparison is exact string match.

4. **Sort order is by expense_date descending:** "Newest first" means sorting by expense_date (the date the expense occurred), not submitted_on (when it was filed). If two claims have the same expense_date, their order doesn't matter.

5. **All fields are returned:** Even if a field is empty (like decided_by for pending claims), it should still be in the JSON output.

6. **No filtering by status:** The tool returns all claims (approved, pending, rejected, etc.) for the employee. Status filtering, if needed, happens elsewhere.

Please review these questions and assumptions. Fill in [Answer]: under each question, or tell me if the assumptions are wrong.
