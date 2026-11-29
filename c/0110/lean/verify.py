"""Check the submitted encoder independently of its recovery and privacy certificates."""
from pathlib import Path

PRIME = 101
PARTIES = 7
BLOCK = 8
SECRET = 5
WIDTH = 43


def encoder():
    source = Path(__file__).with_name("CircleConstructionData.lean").read_text()
    body = source.split("def matrix : Array Nat := #[", 1)[1].split("]", 1)[0]
    packed = [int(word.strip(), 16) for word in body.strip().split(",") if word.strip()]
    if len(packed) != PARTIES * BLOCK or any(x >> (7 * WIDTH) for x in packed):
        raise ValueError("Unexpected encoder dimensions")
    rows = [[(x >> (7 * col)) & 127 for col in range(WIDTH)] for x in packed]
    if any(a >= PRIME for row in rows for a in row):
        raise ValueError("Noncanonical field coefficient")
    return rows


def rank(rows):
    basis = {}
    for source in rows:
        row = source.copy()
        for col, value in enumerate(row):
            if not value:
                continue
            if col not in basis:
                scale = pow(value, -1, PRIME)
                basis[col] = [a * scale % PRIME for a in row]
                break
            pivot = basis[col]
            for j in range(col, len(row)):
                row[j] = (row[j] - value * pivot[j]) % PRIME
    return len(basis)


def main():
    matrix = encoder()
    runs = [{(start + offset) % PARTIES for offset in range(SECRET)}
            for start in range(PARTIES)]
    counts = [0, 0]
    for mask in range(1 << PARTIES):
        parties = {i for i in range(PARTIES) if mask & (1 << i)}
        rows = [row for i, row in enumerate(matrix) if i // BLOCK in parties]
        qualified = any(run <= parties for run in runs)
        # Dimension visible about the secret after quotienting out the mask columns.
        revealed = rank(rows) - rank([row[SECRET:] for row in rows])
        if revealed != (SECRET if qualified else 0):
            raise ValueError(f"Coalition {sorted(parties)} reveals {revealed} dimensions")
        counts[qualified] += 1
    print(f"All {sum(counts)} coalitions passed: {counts[1]} recover, {counts[0]} private.")


if __name__ == "__main__":
    main()
