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


def echelon(rows, prime=PRIME):
    basis = {}
    for source in rows:
        row = source.copy()
        for col, value in enumerate(row):
            if not value:
                continue
            if col not in basis:
                scale = pow(value, -1, prime)
                basis[col] = [a * scale % prime for a in row]
                break
            pivot = basis[col]
            for j in range(col, len(row)):
                row[j] = (row[j] - value * pivot[j]) % prime
    return basis


def rank(rows, prime=PRIME):
    return len(echelon(rows, prime))


def nullspace(rows, prime):
    basis = echelon(rows, prime)
    for free in range(WIDTH):
        if free in basis:
            continue
        vector = [0] * WIDTH
        vector[free] = 1
        for pivot in sorted(basis, reverse=True):
            vector[pivot] = -sum(basis[pivot][j] * vector[j]
                                 for j in range(pivot + 1, WIDTH)) % prime
        if any(sum(a * b for a, b in zip(row, vector)) % prime for row in rows):
            raise ValueError("Invalid kernel vector")
        yield vector


def verify_binary():
    path = Path(__file__).with_name("binary_matrix.txt")
    packed = [int(word, 16) for word in path.read_text().split()]
    if len(packed) != PARTIES * BLOCK or any(word >> WIDTH for word in packed):
        raise ValueError("Unexpected binary encoder dimensions")
    matrix = [[word >> j & 1 for j in range(WIDTH)] for word in packed]
    if any(rank(matrix[i:i + BLOCK], 2) != BLOCK
           for i in range(0, len(matrix), BLOCK)):
        raise ValueError("A binary share does not have full rank")
    runs = [sum(1 << ((start + j) % PARTIES) for j in range(SECRET))
            for start in range(PARTIES)]
    secret = [[int(i == j) for j in range(WIDTH)] for i in range(SECRET)]
    qualified = {mask for mask in range(1 << PARTIES)
                 if any(mask & run == run for run in runs)}
    kernel_generators = []
    maximal_count = 0
    for mask in range(1 << PARTIES):
        rows = [row for i, row in enumerate(matrix) if mask >> (i // BLOCK) & 1]
        view_rank, joint_rank = rank(rows, 2), rank(rows + secret, 2)
        if joint_rank - view_rank != (0 if mask in qualified else SECRET):
            raise ValueError(f"Binary access check failed at mask {mask}")
        if mask in qualified:
            continue
        if all(mask | (1 << i) in qualified for i in range(PARTIES) if not mask >> i & 1):
            if joint_rank != WIDTH:
                raise ValueError(f"Joint map is not injective at mask {mask}")
            kernel_generators.extend(nullspace(rows, 2))
            maximal_count += 1
    if rank(kernel_generators, 2) != WIDTH or maximal_count != 14:
        raise ValueError("The private kernels do not give the claimed spanning certificate")
    print("Binary encoder: all 128 access checks passed.")
    print("All 14 maximal private joint maps have rank 43 and their view kernels span rank 43.")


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
    verify_binary()


if __name__ == "__main__":
    main()
