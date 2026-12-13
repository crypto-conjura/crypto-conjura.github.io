"""Check affine factorizations and the offset identity on small circuits."""

from random import Random


def bit(row, value):
    return (row & value).bit_count() % 2


def pack(values):
    return sum(value << i for i, value in enumerate(values))


def evaluate(n, gates, outputs, x):
    values = [(x >> i) & 1 for i in range(n)]
    for op, left, right in gates:
        if op == "xor":
            values.append(values[left] ^ values[right])
        elif op == "not":
            values.append(1 ^ values[left])
        else:
            assert op == "and"
            values.append(values[left] & values[right])
    return pack(values[i] for i in outputs)


def affine_wires(n, gates, outputs):
    # Bit zero is the constant column, followed by inputs and then placeholders.
    wires = [1 << (1 + i) for i in range(n)]
    operands = []
    for op, left, right in gates:
        if op == "xor":
            wires.append(wires[left] ^ wires[right])
        elif op == "not":
            wires.append(1 ^ wires[left])
        else:
            assert op == "and"
            wires.append(1 << (1 + n + len(operands)))
            operands.append((wires[left], wires[right]))
    return operands, [wires[i] for i in outputs]


def factor(n, gates, outputs):
    operands, tail = affine_wires(n, gates, outputs)
    basis, span = [], {0: 0}
    mask = (1 << n) - 1
    for row in (row for pair in operands for row in pair):
        form = (row >> 1) & mask
        if form not in span:
            extension = {key ^ form: code | (1 << len(basis)) for key, code in span.items()}
            span.update(extension)
            basis.append(form)
    r = len(basis)
    core_rows = [
        [((row >> (1 + n)) << (1 + r)) | (span[(row >> 1) & mask] << 1) | (row & 1)
         for row in pair]
        for pair in operands
    ]

    def prefix(x):
        return pack(bit(row, x) for row in basis)

    def core(u):
        values = 1 | (u << 1)
        for j, (left, right) in enumerate(core_rows):
            values |= (bit(left, values) & bit(right, values)) << (1 + r + j)
        return values >> (1 + r)

    def suffix(x, z):
        values = 1 | (x << 1) | (z << (1 + n))
        return pack(bit(row, values) for row in tail)

    return r, len(operands), prefix, core, suffix


def check(n, gates, outputs, rng, require_full_rank=False):
    r, a, prefix, core, suffix = factor(n, gates, outputs)
    inverse = {prefix(x): x for x in range(1 << n)}
    assert len(inverse) == 1 << r
    if require_full_rank:
        assert r == 2 * a
    for x in range(1 << n):
        assert suffix(x, core(prefix(x))) == evaluate(n, gates, outputs, x)
        xi, u = rng.randrange(1 << r), rng.randrange(1 << r)
        w, eta = rng.randrange(1 << a), rng.randrange(1 << len(outputs))
        delta = inverse[xi ^ u]
        ideal = evaluate(n, gates, outputs, x ^ delta)
        output_mask = suffix(delta, w) ^ suffix(0, 0) ^ eta
        assert suffix(x, core(prefix(x) ^ xi ^ u) ^ w) ^ eta == ideal ^ output_mask
    return 1 << n


def main():
    rng = Random(82)
    count = 0
    for n in range(1, 7):
        for _ in range(32):
            gates = []
            for i in range(12):
                gates.append((rng.choice(("and", "not", "xor")),
                              rng.randrange(n + i), rng.randrange(n + i)))
            outputs = rng.sample(range(n + len(gates)), 3)
            count += check(n, gates, outputs, rng)

    # Every AND has two distinct fresh linear forms in this nested recurrence.
    n, gates = 10, [("and", 0, 1)]
    for i in range(1, 5):
        z = n + len(gates) - 1
        gates.extend((("xor", 2 * i, z), ("and", z + 1, 2 * i + 1)))
    count += check(n, gates, [n + len(gates) - 1], rng, require_full_rank=True)
    print(f"Checked {count:,} affine factorizations and shift identities.")


if __name__ == "__main__":
    main()
