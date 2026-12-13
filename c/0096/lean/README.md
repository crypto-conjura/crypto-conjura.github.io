# Replay the four-triple construction

Use the pinned Lean and Mathlib versions in this directory.

~~~sh
lake build
lake env leanchecker -v Statement
python3 check.py
~~~

FourTriples.interiorConflictCheckable gives the alphabet size, word count,
minimum distance, exact pair projection tests, full-word checkability and
extension of every pairwise consistent partial assignment.
