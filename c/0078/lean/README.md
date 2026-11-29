# Quadratic arithmetic PIR

The Lean file checks the finite-alphabet bound after fixing one supported
query, the invertibility of the second query multiplier, and the cubic
interpolation identity over an arbitrary commutative ring. The written
proof supplies the polynomial coefficient count and the protocol.

Run from this directory with the pinned toolchain.

~~~sh
lake exe cache get
lake build
lake env leanchecker -v QuadraticPIR
python3 -I ../verify.py
~~~
