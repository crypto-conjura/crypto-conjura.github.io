"""Replay the finite output-list coupling on small independent oracle tables."""

from collections import Counter
from itertools import permutations
from math import factorial


def transcript(size, first_image, second_image, forward):
    """A deterministic example with repeated, adaptive and final exposures."""
    start = (first_image + second_image) % size
    first = forward(start)
    again = forward(start)
    second = forward((start + 1 + first) % size)
    guess = (second + second_image) % size
    final = forward(guess)
    return first, again, second, guess, final


def from_list(stream):
    cache = {}
    pending = iter(stream)

    def forward(arg):
        if arg not in cache:
            cache[arg] = next(pending)
        return cache[arg]

    return forward


def check(size):
    alphabet = range(size)
    slots = min(3, size)
    streams = tuple(permutations(alphabet, slots))
    tables = tuple(permutations(alphabet))
    completions = factorial(size - slots)
    for target in alphabet:
        conditioned = {values for values in streams if target in values}
        seeded = Counter(rest[:slot] + (target,) + rest[slot:]
                         for rest in permutations([v for v in alphabet if v != target], slots - 1)
                         for slot in range(slots))
        assert seeded == Counter(conditioned)
        assert len(conditioned) * size == len(streams) * slots
        for image in alphabet:
            explicit = Counter(transcript(size, image, target, table.__getitem__)
                               for table in tables)
            exposed = Counter(transcript(size, image, target, from_list(values))
                              for values in streams)
            assert explicit == {trace: count * completions for trace, count in exposed.items()}
            # Use a noninjective first function to check valid-preimage success.
            conditioned_traces = (transcript(size, image, target, from_list(values))
                                  for values in conditioned)
            first_wins = sum(trace[0] % 2 == image % 2 for trace in conditioned_traces)
            joint_wins = 0
            for values in streams:
                trace = transcript(size, image, target, from_list(values))
                if trace[-1] == target and (trace[0] % 2) == (image % 2):
                    assert target in values
                    joint_wins += 1
            assert joint_wins * size * len(conditioned) <= first_wins * len(streams) * slots
    return size * size


if __name__ == '__main__':
    count = sum(check(size) for size in range(2, 7))
    print(f'Exact list/table and conditional-mass replay passed for {count} challenge pairs.')
