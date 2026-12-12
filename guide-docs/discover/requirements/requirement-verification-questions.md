# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing rules, should the rule's text include the heading line itself (e.g., "### FIN-001 Meals") or only the paragraph content below it?

**Options:**
- A) Include the heading in the text field
- B) **Only the paragraph content (recommended)** - The heading is already captured in rule_id and title
- C) Store both as separate fields
- D) Other (please describe)

**Reason:** The test expects `full_content` to start with "FIN-001 Meals", suggesting the heading is part of full_content, but `text` likely holds just the paragraph.

[Answer]: D- From the end of its heading to the next rule heading, or to the end of the handbook.

---

## Question 2: Score clamping
Chroma returns cosine distances. The score should be `1 - distance`, but should negative scores (if distance > 1) be clamped to 0?

**Options:**
- A) **Clamp to [0, 1] range (recommended)** - Ensures scores are always between 0 and 1 as specified
- B) Allow negative scores if they occur
- C) Treat distance > 1 as an error
- D) Other (please describe)

**Reason:** The requirement says "score from 0 to 1", suggesting we should clamp.

[Answer]: A

---

## Question 3: Rule ID extraction order
When finding rule IDs in Gemini's reply, if the same ID appears multiple times (e.g., "FIN-001... see FIN-003... and FIN-001 again"), should we keep only the first occurrence?

**Options:**
- A) **Keep only first occurrence (recommended)** - "in the order the reply first names them" suggests unique IDs
- B) Keep all occurrences including duplicates
- C) Keep all but mark duplicates differently
- D) Other (please describe)

**Reason:** The requirement says "in the order the reply first names them", which implies first occurrence.

[Answer]: D- Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 4: Empty search results
If Chroma returns fewer than TOP_K passages (should never happen with 12 rules), should we return what we have or pad with empty entries?

**Options:**
- A) **Return what we have (recommended)** - Return actual results only
- B) Pad to exactly TOP_K entries
- C) Raise an error
- D) Other (please describe)

**Reason:** Returning actual results is simpler and more practical.

[Answer]: A

---

## Question 5: Whitespace in rule text
When extracting rule text, should we preserve all whitespace (blank lines, indentation) or normalize it?

**Options:**
- A) Preserve exactly as in source
- B) **Trim leading/trailing whitespace only (recommended)** - Keeps content clean without losing structure
- C) Normalize all whitespace to single spaces
- D) Other (please describe)

**Reason:** The rule text includes bullet lists and formatting that should be preserved, but trimming edges keeps it clean.

[Answer]: B

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **Handbook structure is consistent**: Every rule starts with `### **RULE-ID Title**` format matched by RULE_ID_PATTERN
2. **12 rules total**: The handbook has exactly 12 rules as the test expects
3. **No nested headings**: Rules contain only paragraph text and lists, no sub-headings at the same level
4. **Rule IDs are unique**: Each rule ID appears exactly once as a heading in the handbook
5. **Case-sensitive matching**: Rule IDs like FIN-001 are matched case-sensitively in replies
6. **Chroma is configured correctly**: The collection uses cosine distance as configured in build_index.py
