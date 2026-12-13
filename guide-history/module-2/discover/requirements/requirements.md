# Requirements - Module 2: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only the rules the search actually found as sources—never hallucinated rule IDs.

## Functional Requirements

### FR1: Parse handbook into rules
`split_into_rules(text)` splits the cleaned handbook text into 12 rule passages. Each rule is a dict with:
- `rule_id`: extracted from heading (e.g., "FIN-001")
- `title`: extracted from heading (e.g., "Meals")
- `text`: everything from the heading line (including `###` and `**`) to the start of the next heading or end of handbook, with leading/trailing whitespace trimmed
- `full_content`: formatted as `f"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes. `build_index.py` ends with "Rules indexed: 12".

### FR2: Search for closest passages
`search(question)` returns the TOP_K (5) handbook passages most semantically similar to the question, ordered best-first. Each passage dict contains:
- `rule_id`, `title`, `text`, `source`: from Chroma metadata
- `score`: similarity score from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. The meal limit question finds FIN-001.

### FR3: Filter to real rule IDs only
`found_rule_ids(reply, passages)` extracts rule IDs mentioned in Gemini's reply, returning only those IDs that appear in the passages list. IDs are returned in the order the reply first mentions them (duplicates removed). This is plain Python regex matching—no AI call.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. When Gemini mentions FIN-099 (which doesn't exist), it never appears in citations.

## Guardrails

### G1: No hallucinated sources
A rule ID that the search didn't find must never appear as a citation, even if Gemini's reply mentions it. `found_rule_ids()` acts as a filter: only IDs in `passages` are returned.

**Enforcement:** `found_rule_ids()` checks each extracted ID against the `passages` list before including it. The test `test_a_made_up_rule_is_never_shown_as_a_source` verifies this.

### G2: Preserve rule boundaries
When splitting rules, each rule's text must stop at the next rule's heading. No rule can "swallow" the next rule's content.

**Enforcement:** `split_into_rules()` uses `RULE_ID_PATTERN` to find all heading positions, then extracts text between consecutive headings. The test verifies FIN-001's text doesn't contain "FIN-003".

### G3: Score validity
Search scores must stay in the [0, 1] range. Unexpected distance values from Chroma don't break the response.

**Enforcement:** Score calculation clamps: `max(0, min(1, 1 - distance))`. Tests verify scores are between 0 and 1.

## What Changes

**Files modified:**
- `build_index.py`: Implement `split_into_rules()`
- `handbook_search.py`: Implement `search()` and `found_rule_ids()`

**Files unchanged:** `handler.py`, `main.py`, `gemini_client.py`, `ui/`, `tests/test_module2.py` (locked)

## Testing Strategy

**Unit tests:** `tests/test_module2.py` uses a saved handbook copy, fake embeddings, and an ephemeral Chroma collection. No API key needed.

**Integration tests:**
- `uv run build_index.py`: Builds the real index with 12 rules
- `uv run ask.py "What is my meal limit?" --as E012`: Should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012`: Should show no citation for FIN-099
- `uv run check.py`: All checks pass including handbook index check
