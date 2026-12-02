import threading
import unittest

from waitlist import CourseOffering, Status

def make(capacity=2, prereq="MATH101", learners=("a", "b", "c", "d")):
    c = CourseOffering(capacity, prereq)
    for l in learners:
        c.register_learner(l, {prereq} if prereq else set())
    return c

class EnrollTests(unittest.TestCase):
    def test_enroll_with_capacity(self):
        c = make()
        self.assertEqual(c.enroll("a").status, Status.ENROLLED)
        self.assertEqual(c.enrolled, ["a"])

    def test_full_goes_to_waitlist(self):
        c = make(capacity=1)
        c.enroll("a")
        self.assertEqual(c.enroll("b").status, Status.WAITLISTED)
        self.assertEqual(c.waitlist, ["b"])

    def test_duplicate_enroll_and_waitlist(self):
        c = make(capacity=1)
        c.enroll("a"); c.enroll("b")
        self.assertEqual(c.enroll("a").status, Status.ALREADY_ENROLLED)
        self.assertEqual(c.enroll("b").status, Status.ALREADY_WAITLISTED)
        self.assertEqual((c.enrolled, c.waitlist), (["a"], ["b"]))

    def test_prerequisite_failure(self):
        c = make()
        c.register_learner("x", set())
        self.assertEqual(c.enroll("x").status, Status.NOT_ELIGIBLE)
        self.assertEqual((c.enrolled, c.waitlist), ([], []))

    def test_prerequisite_failure_when_full_not_waitlisted(self):
        c = make(capacity=1)
        c.enroll("a"); c.register_learner("x", set())
        self.assertEqual(c.enroll("x").status, Status.NOT_ELIGIBLE)
        self.assertEqual(c.waitlist, [])

    def test_invalid_learner(self):
        c = make()
        for bad in ("ghost", "", None, 5):
            self.assertEqual(c.enroll(bad).status, Status.INVALID)

class DropTests(unittest.TestCase):
    def test_fifo_promotion(self):
        c = make(capacity=1)
        for l in "abcd": c.enroll(l)
        r = c.drop("a")
        self.assertEqual((r.status, r.promoted), (Status.DROPPED, "b"))
        self.assertEqual((c.enrolled, c.waitlist), (["b"], ["c", "d"]))

    def test_drop_without_waitlist_opens_seat(self):
        c = make(capacity=1)
        c.enroll("a")
        r = c.drop("a")
        self.assertIsNone(r.promoted)
        self.assertEqual(c.enroll("b").status, Status.ENROLLED)

    def test_ineligible_front_is_skipped_and_retained(self):
        c = make(capacity=1)
        c.enroll("a"); c.enroll("b"); c.enroll("c")
        c._completed["b"].discard("MATH101")        # b loses eligibility while waiting
        r = c.drop("a")
        self.assertEqual(r.promoted, "c")
        self.assertEqual(c.waitlist, ["b"])          # retained
        c.add_completed("b", "MATH101")
        c.drop("c")
        self.assertEqual(c.enrolled, ["b"])          # promoted once eligible again

    def test_repeated_and_invalid_drops(self):
        c = make(capacity=1)
        c.enroll("a"); c.enroll("b")
        c.drop("a")
        self.assertEqual(c.drop("a").status, Status.NOT_ENROLLED)
        self.assertEqual(c.drop("ghost").status, Status.INVALID)
        self.assertEqual((c.enrolled, c.waitlist), (["b"], []))

    def test_waitlisted_learner_can_leave(self):
        c = make(capacity=1)
        c.enroll("a"); c.enroll("b")
        self.assertEqual(c.drop("b").status, Status.LEFT_WAITLIST)
        self.assertEqual(c.waitlist, [])

class ConcurrencyTests(unittest.TestCase):
    def test_capacity_never_exceeded(self):
        n = 200
        ids = [f"l{i}" for i in range(n)]
        c = make(capacity=10, learners=ids)
        ts = [threading.Thread(target=c.enroll, args=(i,)) for i in ids]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(len(c.enrolled), 10)
        self.assertEqual(len(c.waitlist), n - 10)
        self.assertEqual(len(set(c.enrolled) | set(c.waitlist)), n)

    def test_concurrent_drops_promote_once_each(self):
        ids = [f"l{i}" for i in range(20)]
        c = make(capacity=5, learners=ids)
        for i in ids: c.enroll(i)
        first5 = c.enrolled
        ts = [threading.Thread(target=c.drop, args=(i,)) for i in first5 * 2]  # duplicate drops
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(c.enrolled, ids[5:10])
        self.assertEqual(c.waitlist, ids[10:])

if __name__ == "__main__":
    unittest.main()
