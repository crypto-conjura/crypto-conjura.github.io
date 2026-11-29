# Replay the 3-out-of-5 construction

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
