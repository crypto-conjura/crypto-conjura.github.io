"""Replay finite cases of the ordered-pair walk certificate with exact counts."""

from collections import Counter
from itertools import combinations, combinations_with_replacement


def incidence_graph(left_size, neighborhoods):
    graph = [[] for _ in range(left_size + len(neighborhoods))]
    for right, neighborhood in enumerate(neighborhoods, left_size):
        for left in neighborhood:
            graph[left].append(right)
            graph[right].append(left)
    return graph


def endpoint_counts(graph, start, length):
    counts = {(start, v): 1 for v in graph[start]}
    for _ in range(length - 1):
        following = {}
        for (u, v), count in counts.items():
            for w in graph[v]:
                if w != u:
                    key = (v, w)
                    following[key] = min(3, following.get(key, 0) + count)
        counts = following
    endpoints = Counter()
    for (_, end), count in counts.items():
        endpoints[end] = min(3, endpoints[end] + count)
    return endpoints


def brute_counts(graph, start, length):
    counts = Counter()

    def visit(previous, end, remaining):
        if not remaining:
            counts[end] += 1
            return
        for vertex in graph[end]:
            if vertex != previous:
                visit(end, vertex, remaining - 1)

    visit(None, start, length)
    return counts


def bad_hall_size(neighborhoods):
    for size in range(1, len(neighborhoods) + 1):
        for chosen in combinations(neighborhoods, size):
            if len(set().union(*chosen)) < size:
                return size
    return len(neighborhoods) + 1


def main():
    tested_graphs = route_checks = accepted = rejected = 0
    for left_size, max_right in ((4, 8), (5, 6), (6, 4), (7, 3)):
        possible = list(combinations(range(left_size), 3))
        for right_size in range(1, max_right + 1):
            # Permuting right labels preserves the two properties.
            for neighborhoods in combinations_with_replacement(possible, right_size):
                tested_graphs += 1
                graph = incidence_graph(left_size, neighborhoods)
                bad_size = bad_hall_size(neighborhoods)
                for k in range(1, right_size + 1):
                    rounds = 1 + (2*k - 1).bit_length()
                    correct = True
                    for start in range(len(graph)):
                        capped = endpoint_counts(graph, start, rounds)
                        explicit = brute_counts(graph, start, rounds)
                        assert capped == Counter({i: min(3, c) for i, c in explicit.items()})
                        correct &= all(count < 3 for count in capped.values())
                    assert not correct or k < bad_size
                    accepted += correct
                    rejected += not correct
                    route_checks += 1
    assert accepted > 0 and rejected > 0
    print(f"{tested_graphs:,} incidence graphs, {route_checks:,} exact certificate checks")
    print(f"{accepted:,} accepted, {rejected:,} rejected")


if __name__ == "__main__":
    main()
