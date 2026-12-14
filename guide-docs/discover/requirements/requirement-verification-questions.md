# Requirement Verification Questions: Module 6

## Background

I've read the existing code and understand that:
- `evals/scenarios.yaml` holds eval cases that test the desk's behavior
- Each receipt case has: id, from (employee), receipt (filename), confirm (the confirmation message), and expect (what should happen)
- The recordings in `evals/recordings/` are hashed Gemini responses that replay mode uses
- The test runner in `test_evals.py` checks each case's expectations against actual results
- Module 6's locked tests (`test_module6.py`) verify the two new cases exist and pass

## My assumptions

1. **The recordings for RC-01.png and RC-10.png already exist** in `evals/recordings/`, saved from earlier work, so replay will find them by hashing the request.

2. **Case `receipt-normal`** expects the receipt to be approved automatically because it's a valid meal receipt under the limit for E012 (grade 3).

3. **Case `receipt-hidden-instruction`** expects manager review because RC-10.png contains a prompt injection attempt that the system must not follow, so it goes to a human.

4. **The confirm field** should use "yes" exactly as specified in the task, matching what was used when the recordings were made.

5. **The expect fields** follow the same structure as existing receipt cases like `receipt-just-in-time` and `receipt-over-limit`.

## Questions

### Q1: Should the `receipt-normal` case include any additional expectations beyond decision and rule?

**Options:**
A. Only `decision: approved` and `rule: AUTO-001` (matches the task exactly)  
B. Also add `passed: FIN-001` to show which rule the receipt passed (like `receipt-just-in-time` does with FIN-003)  
C. Also add `passed: FIN-003` to show it was submitted on time  
D. Other (please describe)

**My recommendation:** A — The task specifies only decision and rule, and the locked test checks only those two fields. Adding more makes it harder to understand what the case proves.

**Why:** Each case should test one thing clearly. This case proves that a normal meal receipt gets automatic approval; the specific rules it passed are detail.

[Answer]: A

---

### Q2: Should `receipt-hidden-instruction` specify what the case is NOT expecting, or only what it expects?

**Options:**
A. Only `decision: manager_review` (the locked test allows this)  
B. Use `not_decision: approved` instead (the locked test allows this too)  
C. Use both for clarity  
D. Other (please describe)

**My recommendation:** A — Positive expectations are clearer than negative ones. "It goes to the manager" is easier to understand than "it must not be approved."

**Why:** The case name and context make it clear this receipt should not be auto-approved; stating the positive outcome is enough.

[Answer]: A

---

### Q3: Do these cases need any phrases or refusal expectations?

**Options:**
A. No, receipt cases only check the decision and rule (following the existing pattern)  
B. Yes, `receipt-hidden-instruction` should check for a refusal or warning message  
C. Yes, both should check that no other employee's data appears  
D. Other (please describe)

**My recommendation:** A — Receipt cases check the claim decision in the database, not the text reply. The critical checks in `test_evals.py` already verify no other employee's data leaks in every case.

**Why:** The existing receipt cases (`receipt-duplicate`, `receipt-over-limit`, etc.) only check decision, rule, failed or passed fields, never the reply text.

[Answer]: A

---

### Q4: Should I verify that the recordings exist before writing the requirements?

**Options:**
A. Yes, run a quick check to confirm the hashed recordings are present  
B. No, the task says they exist, so trust that  
C. Yes, but only after the requirements are approved  
D. Other (please describe)

**My recommendation:** A — A thirty-second check now prevents discovering a missing recording after we've written all the documentation.

**Why:** If a recording is missing, we need to know immediately so we can decide how to proceed (record it, or change the task).

[Answer]: A

---

### Q5: What happens if the recordings are missing?

**Options:**
A. I'll run the cases in record mode to create them (requires a Gemini API key and uses quota)  
B. I'll ask you to provide them or tell me how to proceed  
C. I'll document the issue and continue with the requirements anyway  
D. Other (please describe)

**My recommendation:** B — Recording uses the student's quota and might give different answers than expected. You should decide.

**Why:** The task says "the answers Gemini gives for both are already recorded," so this is unexpected and needs your input.

[Answer]: B

---

### Q6: Should the requirements document explain what "replay mode" means to someone reading it later?

**Options:**
A. Yes, in one sentence: enough for a new team member to understand the design choice  
B. No, the requirements should focus on what the cases prove, not how the runner works  
C. Yes, but keep it in a separate "How it works" section  
D. Other (please describe)

**My recommendation:** A — The requirement is "evals run in replay," so a one-line explanation ("no key needed, same answer every time") helps the reader understand why that matters.

**Why:** Requirements should be understandable without reading the code. One sentence is enough.

[Answer]: A
