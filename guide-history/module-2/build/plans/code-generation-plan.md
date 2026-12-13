# Code Generation Plan - Module 2: RAG over the Handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each match, capture the starting position of the heading
- [x] Store all matches with their positions in a list
- [x] For each rule, extract text from the match position to the next match position (or end of text)
- [x] Strip leading and trailing whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content fields
- [x] Verify: runs without error and returns 12 rules

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract the results: ids, metadatas, and distances from query response
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))` for each result
- [x] Add score to each passage dict
- [x] Return the list of passages (already ordered best-first by Chroma)
- [x] Verify: returns passages with all required fields and scores in [0, 1]

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter found IDs to keep only those that exist in the passages set
- [x] Remove duplicates while preserving order (use dict.fromkeys() or manual tracking)
- [x] Return the filtered list of unique rule IDs in order of first mention
- [x] Verify: returns only IDs from passages, in correct order, no duplicates

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all 5 tests pass (live test skipped)
- [x] Check test output for any warnings or issues
- [x] If any test fails, debug and fix before proceeding

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data directory is created
- [x] Verify no errors during download, parsing, embedding, or storage

## Step 6: Test meal limit question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Parse the JSON output
- [x] Verify "FIN-001" appears in the reply text
- [x] Verify citations array includes FIN-001
- [x] Verify all citation IDs are mentioned in the reply (no extra citations)

## Step 7: Test made-up rule rejection
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Parse the JSON output
- [x] Verify "FIN-099" does NOT appear in the citations array
- [x] Verify the reply correctly indicates this rule doesn't exist or isn't found

## Step 8: Run full system check
- [x] Run `uv run check.py`
- [x] Verify all checks pass (8/8)
- [x] Confirm "Handbook Index (Module 2)" check passes
- [x] Review any failures and fix if needed

## Step 9: Write test report
- [x] Document test results with actual command output
- [x] Quote the pytest summary line showing pass/skip counts
- [x] Quote the "Rules indexed" line from build_index.py
- [x] Show citations from both ask.py runs
- [x] Quote the check.py final results line
