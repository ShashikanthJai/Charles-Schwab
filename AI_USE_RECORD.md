# AI Prompt and Use Record

AI tool used: Claude (Anthropic chat assistant). No credentials, secrets or personal data were included in any prompt.

## Prompts and decisions

| # | Prompt (summary) | AI response summary | Decision | Files / decisions informed | Verification |
|---|------------------|---------------------|----------|----------------------------|--------------|
| 1 | Pasted the assessment brief and asked for an explanation of it. | Plain-language breakdown of the feature, acceptance criteria, scope limits and deliverables. | Accepted | Understanding of scope; list of deliverables | Compared against the original brief text |
| 2 | Asked to implement it in Python (no starter project supplied, so the in-memory fallback from the brief was used). | Single-class implementation (`CourseOffering`) with a lock, status-based results, FIFO waitlist, and 13 unit tests. Also drafted DESIGN, README and LIMITATIONS. | Accepted as the working base (see "Own review" below for edits) | `waitlist.py`, `test_waitlist.py`, `DESIGN.md`, `README.md`, `LIMITATIONS.md` | `python3 -m unittest -v` -> 13 tests OK |
| 3 | Asked what needs to be submitted, then asked Claude to check the zip I prepared. | Checklist of deliverables; review found the AI record was an unfilled template and two files were hidden in a nested zip. | Accepted | Final package structure; this record | Re-checked zip contents |

## Assumptions chosen (also in DESIGN.md)
- Prerequisite: learner must have completed the offering's prerequisite course.
- Ineligible learners are rejected and never join the waitlist.
- If a waitlisted learner becomes ineligible, they are skipped but keep their queue position (skip-and-retain).

## Own review notes
- What I checked in the AI output: I read waitlist.py and test_waitlist.py, checked that the code follows the assumptions in DESIGN.md, and ran the tests myself (13 passed).
- What I changed or rejected, and why: No changes made to the code; I accepted the AI's design (single lock, skip-and-retain waitlist policy) after reviewing it.
- Bugs or risks I found: None beyond those listed in LIMITATIONS.md (in-memory only, lock works only within one process).


## Verification evidence
Normal run: `python3 -m unittest -v` -> `Ran 13 tests ... OK`

Deliberate-break checks (run on a temporary copy, code restored afterwards):
- Changed promotion to pick the latest eligible learner instead of the earliest -> `FAILED (failures=2)`
- Removed the capacity check in `enroll` -> `FAILED (failures=7)`
- Restored original code -> `OK` (13 tests)

This shows the tests detect broken FIFO ordering and capacity violations.

