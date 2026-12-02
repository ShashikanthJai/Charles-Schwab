"""CourseWaitlist: enrollment, drop and FIFO waitlist promotion for ONE offering.

In-memory store, thread-safe via a single lock. See DESIGN.md for assumptions.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass
from enum import Enum
from typing import Optional

class Status(str, Enum):
    ENROLLED = "ENROLLED"
    WAITLISTED = "WAITLISTED"
    DROPPED = "DROPPED"
    LEFT_WAITLIST = "LEFT_WAITLIST"
    ALREADY_ENROLLED = "ALREADY_ENROLLED"
    ALREADY_WAITLISTED = "ALREADY_WAITLISTED"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"
    NOT_ENROLLED = "NOT_ENROLLED"
    INVALID = "INVALID"

@dataclass(frozen=True)
class Result:
    status: Status
    message: str = ""
    promoted: Optional[str] = None  # learner promoted by a drop, if any

    @property
    def ok(self) -> bool:
        return self.status in (Status.ENROLLED, Status.WAITLISTED,
                               Status.DROPPED, Status.LEFT_WAITLIST)

class CourseOffering:
    def __init__(self, capacity: int, prerequisite: Optional[str] = None):
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.prerequisite = prerequisite
        self._completed: dict[str, set[str]] = {}   # known learners -> completed courses
        self._enrolled: list[str] = []
        self._waitlist: list[str] = []              # FIFO, index 0 = earliest
        self._lock = threading.Lock()

    # ---- learner registry (stand-in for the starter's learner data) ----
    def register_learner(self, learner_id: str, completed: Optional[set[str]] = None) -> None:
        with self._lock:
            self._completed[learner_id] = set(completed or ())

    def add_completed(self, learner_id: str, course: str) -> None:
        with self._lock:
            self._completed[learner_id].add(course)

    # ---- read-only views ----
    @property
    def enrolled(self) -> list[str]:
        with self._lock:
            return list(self._enrolled)

    @property
    def waitlist(self) -> list[str]:
        with self._lock:
            return list(self._waitlist)

    # ---- operations ----
    def enroll(self, learner_id: str) -> Result:
        with self._lock:
            if not self._known(learner_id):
                return Result(Status.INVALID, "unknown or empty learner id")
            if learner_id in self._enrolled:
                return Result(Status.ALREADY_ENROLLED, "already enrolled")
            if learner_id in self._waitlist:
                return Result(Status.ALREADY_WAITLISTED, "already on waitlist")
            if not self._eligible(learner_id):
                return Result(Status.NOT_ELIGIBLE, f"missing prerequisite {self.prerequisite}")
            if len(self._enrolled) < self.capacity:
                self._enrolled.append(learner_id)
                return Result(Status.ENROLLED)
            self._waitlist.append(learner_id)
            return Result(Status.WAITLISTED, f"position {len(self._waitlist)}")

    def drop(self, learner_id: str) -> Result:
        with self._lock:
            if not self._known(learner_id):
                return Result(Status.INVALID, "unknown or empty learner id")
            if learner_id in self._waitlist:
                self._waitlist.remove(learner_id)
                return Result(Status.LEFT_WAITLIST)
            if learner_id not in self._enrolled:
                return Result(Status.NOT_ENROLLED, "not enrolled (repeated or invalid drop)")
            self._enrolled.remove(learner_id)
            promoted = self._promote_one()
            return Result(Status.DROPPED, promoted=promoted)

    # ---- internals (call only with lock held) ----
    def _known(self, learner_id) -> bool:
        return isinstance(learner_id, str) and learner_id in self._completed

    def _eligible(self, learner_id: str) -> bool:
        return self.prerequisite is None or self.prerequisite in self._completed[learner_id]

    def _promote_one(self) -> Optional[str]:
        """Promote earliest ELIGIBLE waitlisted learner. Ineligible learners are
        skipped but KEEP their place (skip-and-retain policy)."""
        if len(self._enrolled) >= self.capacity:
            return None
        for i, lid in enumerate(self._waitlist):
            if self._eligible(lid):
                del self._waitlist[i]
                self._enrolled.append(lid)
                return lid
        return None
