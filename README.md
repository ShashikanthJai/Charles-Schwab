# CourseWaitlist (Python, no dependencies)
Requires Python 3.9+.

## Run the tests
```
python3 -m unittest -v
```

## Usage
```python
from waitlist import CourseOffering
c = CourseOffering(capacity=2, prerequisite="MATH101")
c.register_learner("a", {"MATH101"})
print(c.enroll("a"))   # Result(status=ENROLLED ...)
print(c.drop("a"))
```
See DESIGN.md (design and assumptions), AI_USE_RECORD.md (AI use and verification) and LIMITATIONS.md.
