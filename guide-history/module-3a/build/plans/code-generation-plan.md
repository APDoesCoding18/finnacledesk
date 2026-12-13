# Code Generation Plan: Module 3a - Expense Claims Tool

This plan lists every code change in order. Each checkbox will be ticked as I complete that step.

## Step 1: Add CSV reading helper function
- [x] Import `csv` module at the top of server.py
- [x] Import `Path` from pathlib
- [x] Create function `load_expense_claims()` that:
  - [x] Opens `data/expense_claims.csv` relative to the project folder
  - [x] Uses csv.DictReader to read all rows
  - [x] Returns a list of dictionaries with all 8 fields
  - [x] Converts amount field from string to int

**Why this step:** Separates data loading from business logic. Makes the tool function cleaner and testable.

## Step 2: Define empty input model
- [x] Create class `GetMyExpenseClaimsInput(BaseModel)` with:
  - [x] No fields defined (empty class body or just `pass`)
  - [x] A docstring: "No inputs: the tool identifies the asker from request metadata."

**Why this step:** Pydantic enforces that the tool accepts zero arguments, so the AI model has no way to specify an employee ID.

## Step 3: Implement the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write docstring for the AI model that describes:
  - [x] What the tool returns (JSON list of expense claims)
  - [x] That it takes no input
  - [x] All 8 fields and their formats (dates as YYYY-MM-DD, amounts in rupees)
  - [x] That claims are sorted newest first
- [x] Inside the function:
  - [x] Extract asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
  - [x] Validate asker exists: if None, raise ValueError with message "No asker_id in request metadata; asker authentication required"
  - [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - [x] Load all claims: `all_claims = load_expense_claims()`
  - [x] Filter to asker's claims: list comprehension where `c["employee_id"] == asker_id`
  - [x] Sort by expense_date descending: `sorted(..., key=lambda c: c["expense_date"], reverse=True)`
  - [x] Return JSON: `json.dumps(filtered_sorted_claims, ensure_ascii=False)`

**Why this step:** This is the core tool implementation. The order matters: validate asker before loading data, filter before sorting.

## Step 4: Verify the implementation
- [x] Check that no `print()` statements exist in new code (only logger.info/error)
- [x] Verify the tool is defined after the comment "# Module 3a: add the get_my_expense_claims tool below this line."
- [x] Confirm all imports are at the top of the file

**Why this step:** Final check before running tests. Ensures logging goes to stderr and code is in the right location.

---

**Total scope:** About 50-60 lines of new code in one file (server.py).
