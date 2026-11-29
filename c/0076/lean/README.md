# Replay the 3-out-of-5 construction

Roni Con, Ray Li and Noam Mazor proved existence with six-bit shares for
five parties. This package checks a construction with 24-bit shares and
48 fair dealer bits. [Prior resolution](https://eprint.iacr.org/2026/2145)

Use the pinned Lean and Mathlib versions in this directory.

~~~sh
lake build
lake env leanchecker -v Statement
python3 check.py
~~~

`PerfectAnonymous.perfectUniformSharing` asserts recovery for every ordered
triple of distinct seats, a unique dealer seed for every ordered forbidden
pair, and uniform singleton fibers. The encoder's seed and share types have
cardinalities \(2^{48}\) and \(2^{24}\), respectively. The independent Python
checker exhausts the scalar reconstruction and pair-projection checks.
