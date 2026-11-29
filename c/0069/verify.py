"""Check the projection product inequality and box counts in small cases."""

from itertools import combinations, product
from math import prod


def check_cube():
    points = tuple(product(range(2), repeat=3))
    projections = tuple(tuple(i for i in range(3) if mask & 1 << i) for mask in range(1, 8))
    cases = 0
    for support in range(1, 1 << len(points)):
        hint = tuple(point for i, point in enumerate(points) if support & 1 << i)
        sizes = [len({tuple(point[j] for j in axes) for point in hint}) for axes in projections]
        for selection in range(1, 1 << len(projections)):
            used = [i for i in range(len(projections)) if selection & 1 << i]
            cover = min(sum(axis in projections[i] for i in used) for axis in range(3))
            if cover:
                assert prod(sizes[i] for i in used) >= len(hint)**cover
                cases += 1
    return cases


def check_box():
    for dimension in range(1, 5):
        points = tuple(product(range(4), repeat=dimension))
        for width in (1, 2, 4):
            boxes = {}
            for point in points:
                boxes.setdefault(tuple(x // width for x in point), []).append(point)
            for axes_per_projection in range(1, dimension + 1):
                projections = tuple(combinations(range(dimension), axes_per_projection))
                total = sum(len({tuple(point[j] for j in axes) for point in box})
                            for box in boxes.values() for axes in projections)
                assert total * width**(dimension - axes_per_projection) == len(projections) * len(points)


if __name__ == "__main__":
    cases = check_cube()
    check_box()
    print(f"Projection products checked on {cases:,} cube cases. Box equality also checked.")
