# Five consecutive participants on a seven-person circle

`Statement.lean` defines the claim `CircleSharing.EightForFive`. The
access test uses the five positions from each starting point modulo seven.
Bit zero denotes participant zero. Rows 0–7 belong to participant zero,
rows 8–15 to participant one, and so on.

`Proof.lean` proves `CircleSharing.eightForFive`. The dealer fixes
coordinates 0–4 to the secret and draws the other 38 independently and
uniformly from the field of order 101. For each observation the fiber in the
statement counts exactly the dealer choices producing it. Every secret has
the same denominator, 101^38, so a bijection of these fibers gives equality
of conditional probabilities, including for impossible observations.

`CircleConstructionData.lean` contains the encoder, the decoders for seven
minimal qualified sets, and translations for fourteen maximal forbidden sets.
Each hexadecimal integer encodes one row. Coefficient j is the seven-bit digit
at offset 7j, starting at the least significant end.

`WeightRigidity.lean` proves constant dealer weights from injective joint
maps, private-view mass factorization, and view periods spanning the dealer
group. `binary_matrix.txt` has the companion binary encoder, one 43-bit
row per hexadecimal line. `verify.py` checks its access rule and the
injectivity and spanning hypotheses over the binary field.

From this directory:

```sh
lake exe cache get
lake build
lake env leanchecker -v Proof
python3 -I verify.py
```

The Python check uses only the encoder. For each of the 128 coalitions it
computes the rank of its row block minus the rank restricted to randomness
columns. This difference is the dimension of the secret visible to the
coalition. It must be five when the coalition contains a run and zero otherwise.
