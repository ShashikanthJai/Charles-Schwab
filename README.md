# CourseWaitlist (Python, no dependencies)

Requires Python 3.9+.
    python3 -m unittest -v        # run all 13 tests
Usage:
    from waitlist import CourseOffering
    c = CourseOffering(capacity=2, prerequisite="MATH101")
    c.register_learner("a", {"MATH101"})
    print(c.enroll("a"))   # Result(status=ENROLLED ...)
    print(c.drop("a"))
