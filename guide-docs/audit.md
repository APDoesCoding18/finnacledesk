# Module 6 Audit Trail

## Start, 2026-12-14T06:28:40Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, tests and checklist, created guide-state.md and audit.md
**Decision:** Starting Module 6 at the Requirements stage

## Requirements (questions), 2026-12-14T06:35:17Z
**Student said:** "i have filled all the answers in the file, approve and proceed"
**Done:** Student answered all 6 questions with option A (my recommendations)
**Decision:** Answers approved, proceeding to write requirements.md

## Requirements (approval), 2026-12-14T06:36:24Z
**Student said:** "approve and proceed"
**Done:** Wrote requirements.md with goal, 3 functional requirements (R1: receipt-normal, R2: receipt-hidden-instruction, R3: replay mode), 3 guardrails (only scenarios.yaml changes, exact case IDs, no API calls), and test mappings
**Decision:** Requirements approved, proceeding to execution plan

## Execution plan, 2026-12-14T06:37:38Z
**Student said:** "approve and proceed"
**Done:** Wrote execution-plan.md specifying one file to change (scenarios.yaml), three test commands to run, and one unit of work
**Decision:** Execution plan approved, proceeding to code generation plan

## Code generation plan, 2026-12-14T06:38:43Z
**Student said:** "approve and proceed"
**Done:** Wrote code-generation-plan.md with 7 steps: read scenarios.yaml, add receipt-normal case, add receipt-hidden-instruction case, run three test commands, write test report
**Decision:** Code generation plan approved, proceeding to code and test run

## Code and test run, 2026-12-14T06:45:24Z
**Student said:** (implicit approval to proceed after plan approval)
**Done:** Added receipt-normal and receipt-hidden-instruction cases to scenarios.yaml; ran test_module6.py (3 passed), MODEL_MODE=replay pytest evals (14 of 14 passed, 0% hallucination, $0.0090 cost, 3.73s median latency), pytest (62 passed); wrote test-report.md
**Decision:** All tests passed, code and test run complete, ready for Finish

## Finish, 2026-12-14T06:45:39Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md and audit.md with timestamps; Module 6 complete with two eval cases added to scenarios.yaml; all 14 evals pass in replay mode with 0% hallucination rate; ready to stage and commit
**Decision:** Proceeding to stage files, check for keys, and commit
