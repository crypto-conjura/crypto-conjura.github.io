# A lower bound for five consecutive participants among seven

The seven share variables have indices 0 through 6. Variable 7 is the secret.
The access test uses addition modulo seven, including wraparound runs.

| File | What to check |
|---|---|
| Statement.lean | A uniform secret, reconstruction on every positive-probability outcome, and independence for every forbidden view. Share alphabets may differ. |
| CircleFourSampleBound.lean | The conditional-product construction proves the four-sample inequality for every finite joint law. |
| CircleAccessSymmetry.lean | Sum over the fourteen symmetries. Homogeneity makes this equivalent to averaging. |
| CircleEntropyCertificate.lean | The concrete masks of all fifteen nonnegative terms, reduced using the access equalities and symmetry. |
| CircleGeneralCertificate.lean | The positive integer combination yielding the factor 50/33. |
| Proof.lean | The theorem circleLowerBound and the margin above 3/2 in circle_line_gap. |
| CopyLeakage.lean | Expresses the five-variable entropy deficit in terms of the leakage of a re-dealt share. |
| CopyRigidity.lean | Retains both four-sample slack terms and checks the zero-variance lemma. |
| ConditionalMatrix.lean | Checks the log-likelihood Jensen step and the matrix-norm bound for a variable number of samples. |
| ReplicaDiagonal.lean | Checks the likelihood-ratio estimate and the algebraic finite-alphabet bound. |
| JointRecoveryCertificate.lean | Checks the arithmetic of the copy estimate and the coefficient sum for the bound with common information between a joint view and a single share. |
| ResidualDependence.lean | Checks both coefficient sums, interpolation in the entropy exponent, and the leakage arithmetic. |

A dealer for any finite scheme induces a finite joint distribution by choosing
the secret uniformly and running the dealer. One can take the sample space
to be the finite set of secret/share tuples, even for a dealer with an
infinite internal random tape. Equal view distributions for every secret
give the independence used by PerfectCircleLaw. Reconstruction makes the
secret a function of each qualified view on the support. For the converse
translation of privacy, each secret has positive probability.

The theorem admits any common upper bound on the seven log-alphabet sizes.
Taking their maximum gives the information ratio of the scheme. The lower
bound holds uniformly under an infimum over schemes. The line value 3/2
is Herranz–Sáez, Theorem 6. The arithmetic comparison with this constant
is in Lean.

From this directory, with the pinned Lean toolchain available:

~~~sh
lake exe cache get
lake build
lake env leanchecker -v Proof
lake env leanchecker -v ConditionalMatrix CopyLeakage CopyRigidity ReplicaDiagonal JointRecoveryCertificate ResidualDependence
python3 -I verify.py
~~~

The Python check uses only integer arithmetic and the five-seat rule to
expand the proof note's certificate. The Lean proof additionally verifies
the conditional-copy inequality used by that calculation.
