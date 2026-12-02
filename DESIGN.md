# Design Specification: CourseWaitlist

## Service boundary
One class, `CourseOffering`, models a single offering: capacity, one prerequisite,
an enrolled list and a FIFO waitlist. In-memory store (no starter was supplied).
Learner records are a stand-in registry: `learner_id -> set of completed courses`.
Out of scope: catalog, UI, payments, identity, multi-term, persistence.

## API
- `enroll(learner_id) -> Result`
- `drop(learner_id) -> Result` (`Result.promoted` names whoever got the seat)
- Results carry a `Status` enum, never exceptions, so bad input cannot leave
  half-updated state. Only an invalid constructor capacity raises.

## Assumptions
1. Prerequisite: a learner is eligible if the offering has no prerequisite, or the
   learner's completed set contains it.
2. Ineligible learners are NOT enrolled and NOT added to the waitlist
   (`NOT_ELIGIBLE`).
3. Eligibility can change while waiting (e.g. a completed course is removed or
   added). **Policy: skip-and-retain.** On promotion the queue is scanned in order;
   the first eligible learner is promoted; ineligible ones are skipped but keep
   their position and are reconsidered on the next opening.
4. A waitlisted learner who calls `drop` leaves the waitlist (`LEFT_WAITLIST`).
5. Unknown/empty/non-string learner ids are `INVALID`.

## Invariants
- `len(enrolled) <= capacity`
- A learner is in at most one of: enrolled, waitlist; never twice in either.
- Waitlist order = arrival order; promotion removes only the chosen entry.
- After any operation, if a seat is free then no eligible learner is waitlisted.

## Concurrency
A single `threading.Lock` guards every public operation, making each
enroll/drop (including promotion) atomic. Tests: 200 concurrent enrolls into
10 seats; concurrent duplicate drops.

## Tradeoffs
- Single lock: simple and correct; fine for one offering, not for scale.
- List `remove`/scan is O(n); acceptable for waitlist sizes here.
- Skip-and-retain is fairer than discarding but means a stale ineligible entry
  stays until they drop or become eligible.
