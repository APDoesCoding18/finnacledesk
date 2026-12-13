# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, sorted newest first. This is the desk's first tool for private data, so the critical requirement is isolation: an employee must never see another employee's claims.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns expense claims where `employee_id` matches the asker's ID from request metadata. Claims of other employees are never returned.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.

### FR2: Sort by newest expense date first
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** `test_claims_come_newest_first` verifies E012's claims come as [EXP-0031, EXP-0027], where 0031 has expense_date 2026-12-02 and 0027 has 2026-11-20.

### FR3: Return all required fields
Each claim includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numbers in rupees.

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields are present and expense_date is "2026-12-07".

### FR4: Accept no input parameters
The tool has zero input parameters. The model cannot specify which employee's claims to fetch.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR5: Return empty list for employees with no claims
If the asker has no claims (new employee or non-existent ID), return `[]` not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR6: Reject calls with no asker
If `asker_id` is missing from request metadata, raise an error. The message must contain "asker" (lowercase) and state that authentication is required.

**Test:** `test_a_call_with_no_asker_is_refused` checks the tool returns isError=true and the message mentions "asker".

## Guardrails (what must never happen)

### G1: Cross-employee data leak
**What:** An employee must never see another employee's claims, regardless of how the question is phrased or what arguments are passed.

**How enforced:** The tool accepts zero input parameters (enforced by Pydantic model with no fields). The employee ID comes only from `ctx.request_context.meta.asker_id`, which the desk sets and the model never writes.

### G2: Anonymous access
**What:** The tool must never return claims when the caller's identity is unknown.

**How enforced:** If `getattr(ctx.request_context.meta, "asker_id", None)` returns None, the tool raises an error immediately, before reading any data.

### G3: Output channel contamination
**What:** The MCP server communicates over standard output. Any print statement breaks the connection.

**How enforced:** Use `logger.info()` and `logger.error()` which write to standard error. Never use `print()` in the tool code.

## Testing Strategy

1. **Unit tests** (tests/test_module3a.py, locked):
   - Tool exists in MCP server's tool list
   - E017 sees only EXP-0033
   - E012 sees EXP-0031 and EXP-0027 in that order
   - All eight fields present in correct formats
   - Input schema has no properties
   - Call without asker_id raises error mentioning "asker"
   - E999 (unknown) gets empty list

2. **Manual verification** (success criteria):
   - `uv run tools_check.py --as E017` lists EXP-0033 only
   - `uv run tools_check.py --as E012` lists E012's claims only
   - `uv run check.py` passes all checks

3. **Data quality** (implicit):
   - CSV file exists and is readable
   - Data loads correctly from data/expense_claims.csv
   - Sorting by expense_date works correctly
