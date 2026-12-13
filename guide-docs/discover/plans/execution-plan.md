# Execution Plan: Module 3a - Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool function with:
- Empty Pydantic input model (no fields)
- Tool decorator with comprehensive docstring describing output format
- Logic to read asker_id from context metadata
- CSV reading and filtering by employee_id
- Sorting by expense_date descending
- JSON output with all 8 fields per claim

**Why this file:** This is where MCP tools are defined. The existing `search_handbook` tool shows the exact pattern to follow.

## Work Sequence

### Step 1: Add CSV reading helper
Create a function to read `data/expense_claims.csv` and return all claims as a list of dictionaries. This separates data loading from business logic.

### Step 2: Define the input model
Create an empty Pydantic model (inherits from BaseModel, has no fields) to enforce zero inputs.

### Step 3: Implement the tool function
Add `@mcp.tool()` decorated function that:
1. Extracts asker_id from context using getattr
2. Validates asker_id exists (raise error if None)
3. Loads all claims from CSV
4. Filters to claims where employee_id matches asker_id
5. Sorts by expense_date descending
6. Returns JSON string

### Step 4: Add logging
Log the call with asker_id to stderr (following the search_handbook pattern).

## Tests to Run

1. **Automated tests:** `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. **Manual verification:** `uv run tools_check.py --as E017` and `--as E012` to verify correct filtering
3. **Code quality:** `uv run check.py` to verify no issues

## What We Will NOT Do

- Change any other files (mcp_runtime.py, handler.py, tests are all given and working)
- Add caching or performance optimization (single CSV file is small enough)
- Add claim status filtering or date range filters (out of scope)
- Validate CSV data formats (trust the data file)
- Add a web UI or chat integration (Module 3b handles that)

## Estimated Scope

One unit of work: a single tool function in one file, with a helper for CSV reading. About 50-60 lines of code total.
