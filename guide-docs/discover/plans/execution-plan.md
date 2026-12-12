# Execution Plan - Module 2: RAG over the Handbook

## Overview
Implement three functions to enable retrieval-augmented generation: parse the handbook into rules, search for relevant passages using embeddings, and filter citations to prevent hallucinated rule IDs.

## Files to Modify

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError)

**How it works:**
- Use the given `RULE_ID_PATTERN` regex to find all rule headings in the text
- Extract rule_id and title from each match
- For each rule, capture text from the heading line to the start of the next heading (or end of handbook)
- Trim leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with rule_id, title, text, full_content

**Why this order:** Parsing happens first because the index build depends on it. Without rule splitting, we can't embed or search.

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError)

**How it works:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query()` with the embedding to find TOP_K closest passages
- For each result, extract metadata and calculate score as `max(0, min(1, 1 - distance))`
- Return list of dicts with rule_id, title, text, source, score, ordered best-first

**Why this order:** Searching comes second because it depends on the index being built correctly.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError)

**How it works:**
- Use the RULE_ID regex to find all rule IDs mentioned in the reply text
- Build a set of rule IDs that appear in the passages list
- Filter the found IDs to keep only those in the passages set
- Return IDs in order of first mention, with duplicates removed

**Why this order:** Citation filtering comes last because it depends on search results being available.

## Tests to Run

### Unit tests (fake embeddings, no API key needed)
```bash
uv run pytest tests/test_module2.py -v
```
Expected: All tests pass except the `@pytest.mark.live` test (skipped)

### Integration tests (real Gemini API)
```bash
# Build the index
uv run build_index.py

# Test meal limit question (should cite FIN-001)
uv run ask.py "What is my meal limit?" --as E012

# Test made-up rule (should show no citation for FIN-099)
uv run ask.py "What does rule FIN-099 say?" --as E012

# Full system check
uv run check.py
```

Expected: Index builds with 12 rules, meal question cites FIN-001, FIN-099 shows no citation, all checks pass.

## What We Will NOT Do

- Change the download logic, embedding, or Chroma storage in `build_index.py`
- Modify the given functions `open_collection()` or `embed_question()` in `handbook_search.py`
- Change `handler.py`, `main.py`, `gemini_client.py`, or the UI
- Modify the locked test file `tests/test_module2.py`
- Add logging, caching, or performance optimization beyond what the requirements specify
- Handle edge cases not covered by the tests (empty handbook, malformed rules, etc.)

## Estimated Scope
Three small functions, approximately 60 lines of code total. Each function is independent and can be tested separately.
