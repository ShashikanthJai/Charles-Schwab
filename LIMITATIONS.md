# Limitations / Follow-up Risks
- In-memory only; state is lost on restart. A real DB would need row locks or
  serializable transactions instead of a process-local lock.
- Lock is per process; multiple workers would break atomicity.
- Eligibility is evaluated only at enroll/promotion time; no notification of
  skipped learners.
- No waitlist size cap or time limit for accepting an offered seat (promotion is automatic).
- Learner registry is a stub for the starter's learner model.
