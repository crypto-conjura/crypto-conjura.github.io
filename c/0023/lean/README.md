# Squared densities and mean influence

The Lean module verifies the pointwise bound for complex squared
magnitudes, the weighted Cauchy–Schwarz estimate for finite mixtures,
and the contradiction at the stated threshold. The written proof
establishes the coordinate degree, constructs the separator, and
applies the covariance inequality.

Run from this directory with the pinned toolchain.

~~~sh
lake exe cache get
lake build
lake env leanchecker -v CompatibilityDensity
~~~
