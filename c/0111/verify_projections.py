"""Replay binary linear realizations of all eight proper maximal projections."""

from pathlib import Path


def span(words):
    values = {0}
    for word in words:
        values.update({word ^ previous for previous in values})
    return values


def binary_rank(words):
    pivots = {}
    for word in words:
        while word:
            leading = word.bit_length()
            if leading not in pivots:
                pivots[leading] = word
                break
            word ^= pivots[leading]
    return len(pivots)


def dimensions_without_secret():
    # Seven triangle labels followed by seven extra pair labels.
    labels = (84, 82, 74, 42, 41, 37, 21, 72, 68, 36, 34, 18, 17, 9)
    relation_span = span((12320, 3076, 832, 8344, 6211, 1592, 391))
    assert len(relation_span) == 2**6
    # Distinct points of each L_i are represented by distinct coset minima.
    subspaces = []
    for seat in range(7):
        incident = [1 << j for j, label in enumerate(labels) if label >> seat & 1]
        subspaces.append({min(word ^ r for r in relation_span) for word in span(incident)})
    assert all(len(part) == 2**4 for part in subspaces)
    assert len(set.intersection(*subspaces)) == 1
    for view in range(128):
        missing = [part for seat, part in enumerate(subspaces) if not (view >> seat & 1)]
        if missing:
            common = len(set.intersection(*missing))
            assert common == 1 << (common.bit_length()-1)
            # The eight quotient spaces contribute the common dimension.
            # Distinct lines in the final three coordinates add one only
            # for a singleton list of missing seats.
            dependency = 8*(common.bit_length()-1) + (len(missing) == 1)
        else:
            dependency = 83
        yield view, 50*view.bit_count() - dependency


def dimensions_without_seat_six():
    # E1, E2, E3 and P occupy the first 32 bits of V. In path order
    # 2,4,1,3, the four 16-dimensional spaces are as in the proof.
    e1, e2, e3, p = (tuple(1 << (8*j+b) for b in range(8)) for j in range(4))
    diagonal = tuple(left ^ right for left, right in zip(p, e2))
    core = {2: e1+p, 4: e1+e2, 1: e2+e3, 3: e3+diagonal}
    images = {i: quotient_images(generators) for i, generators in core.items()}
    # Relation space in the ambient share and secret coordinates. Every
    # relation row is the image of one basis vector in V x V.
    rows = []
    for left in (True, False):
        for j in range(33):
            word = (1 << (50*(0 if left else 5)+j)) | (1 << (300+j))
            for i in range(1, 5):
                block = (1 << j) | ((0 if left else images[i][j]) << 33)
                word |= block << (50*i)
            rows.append(word)
    assert binary_rank(rows) == 66
    live = (1 << 333)-1
    for seats in range(64):
        for has_secret in (False, True):
            visible = sum(((1 << 50)-1) << (50*i) for i in range(6) if seats >> i & 1)
            if has_secret:
                visible |= ((1 << 33)-1) << 300
            dependency = 66 - binary_rank(word & (live ^ visible) for word in rows)
            yield seats | (128 if has_secret else 0), visible.bit_count() - dependency


def quotient_images(generators):
    pivots = {}
    for word in generators:
        while word.bit_length() in pivots:
            word ^= pivots[word.bit_length()]
        assert word
        pivots[word.bit_length()] = word
    free = [j for j in range(33) if j+1 not in pivots]
    assert len(free) == 17
    images = []
    for j in range(33):
        representative = 1 << j
        for pivot, word in sorted(pivots.items(), reverse=True):
            if representative >> (pivot-1) & 1:
                representative ^= word
        images.append(sum(1 << k for k, col in enumerate(free) if representative >> col & 1))
    return images


def profile(mask):
    chairs, includes_secret = mask & 127, bool(mask & 128)
    runs = [sum(1 << ((i+j) % 7) for j in range(5)) for i in range(7)]
    authorized = any(chairs & run == run for run in runs)
    k = chairs.bit_count()
    if k == 4:
        exceptional = any(chairs == sum(1 << ((i+j) % 7) for j in (0, 1, 3, 5))
                          for i in range(7))
        shares = 192 if exceptional else 200
    elif k == 5:
        shares = 250 if authorized else 234
    else:
        shares = min(50*k, 267)
    return shares + 33*(includes_secret and not authorized)


def main():
    path = Path(__file__).with_name("profile.txt")
    values = [profile(mask) for mask in range(256)]
    if path.exists():
        assert values == list(map(int, path.read_text().split()))

    def information(a, b, conditioned):
        return (values[a | conditioned] + values[b | conditioned]
                - values[a | b | conditioned] - values[conditioned])

    for i in range(8):
        a = 1 << i
        assert values[255] >= values[255 ^ a]
        for j in range(i):
            b = 1 << j
            for u in range(256):
                if not u & (a | b):
                    assert information(a, b, u) >= 0
    a, b, c, d, s, t = 64, 32, 4, 16, 128, 11
    assert (information(a, d, t) + 3*information(a, c, t)
            + 3*information(b, s, c | t) + 3*information(a, d, c | s | t)
            + 6*information(b, d, a | t) + 10*information(b, a, d | t)
            - 4*information(a, b, t)) == 0
    assert values[1] == 50 and values[128] == 33

    excluded_secret = dict(dimensions_without_secret())
    excluded_one_seat = dict(dimensions_without_seat_six())
    assert len(excluded_secret) == 128 and len(excluded_one_seat) == 128
    for mask, value in excluded_secret.items():
        assert not mask & 128 and value == profile(mask), mask
    for mask, value in excluded_one_seat.items():
        assert not mask & 64 and value == profile(mask), mask
        for offset in range(7):
            rotation = (mask & 128) | sum(1 << ((i+offset) % 7) for i in range(7) if mask >> i & 1)
            assert value == profile(rotation), (mask, offset)
    print("All 1,024 coordinates of the eight binary linear projections match.")


if __name__ == "__main__":
    main()
