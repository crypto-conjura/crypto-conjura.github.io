# AICR 0075 and the Lean statement

[Beimel, Ishai, Kushilevitz and Li](https://opencryptology.org/2025/1978/versions/20260428T172000Z.pdf) pose the threshold question on printed p. 7. Definition 2.2 on pp. 12–13 specifies the dealer, reconstruction, privacy and share-size convention. The equal-support viewpoint on p. 2 is attributed there to Beimel and Franklin.

| Source requirement | Lean declaration and meaning |
| --- | --- |
| A family for all threshold instances | `AICR0075.SublogThresholdSharing` in [Statement.lean](Statement.lean) chooses one size bound and gives a dealer at every natural number of participants at least two. At two, the empty coalition is unauthorized. |
| One bit and finite randomized sharing | `WeakPrivacy.Dealer` in [WeakPrivacy.lean](WeakPrivacy.lean) maps a Boolean and a coin outcome to one share per party. Positive weights sum to one separately for each bit. Finite output laws can take their positive-mass rows as coin outcomes. |
| Perfect reconstruction | `Dealer.WeakThreshold` requires `Dealer.Decodes` on every coalition of size at least the threshold. A decoder is total and correct for every bit and coin outcome. |
| One positive privacy parameter per scheme | `Dealer.PrivateAt` compares the probabilities of the same view under every ordered pair of bits for every smaller coalition. `WeakThreshold` puts the existential parameter outside these quantifiers and requires it to be at most one. |
| Maximum share size is sublogarithmic | The statement bounds each party’s base-two log alphabet size by the same function, whose ratio to the base-two log of the party count tends to zero. This bounds the finite maximum. Conversely the maximum itself supplies such a bound. Values below two do not affect the limit. |

[Proof.lean](Proof.lean) proves the statement as `AICR0075.sublogThresholdSharing`. Its witness in [ModFive.lean](ModFive.lean) has five symbols per participant. `scheme_privacy` proves the parameter is the reciprocal of the larger table size. The uniform bound of 1/16 in the proof note is a separate counting argument.

## Replay

From this directory, run `lake build` for a fresh checkout with Elan installed. The toolchain and dependency revisions are pinned. To verify from a populated dependency cache, run:

```sh
lake --offline build
lake env leanchecker -v Proof
python3 check_mod_five.py --max-n 8
```

The Python check exhausts the 25 pairs of residue sums and every coalition of the two boundary sizes for 2 through 8 participants. For an independent kernel replay, use matching `leanexport` and `nanoda_bin` binaries with the supplied axiom allowlist:

```sh
set -o pipefail
bindir="$(lean --print-prefix)/bin"
lake env "$bindir/leanexport" Proof -- AICR0075.sublogThresholdSharing \
  WeakPrivacy.ModFive.scheme_privacy WeakPrivacy.ModFive.alphabet_size \
  | "$bindir/nanoda_bin" nanoda.json
```
