# Modular packing of two field answers

`Packing.lean` checks the unique collision slope for distinct field pairs,
the union bounds for false acceptance, and honest acceptance for every raw
slope. It also checks injectivity when the slope avoids all nonzero differences
in a supplied difference box. The written proof supplies the geometry of that
box, the decoder, and the application to the circuit-satisfiability FLPCP.

Run from this directory with the pinned toolchain.

~~~sh
lake exe cache get
lake build
lake env leanchecker -v Packing
python3 -I ../verify.py
~~~
