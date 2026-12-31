import random


def random_cycle(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)

    shuffled = list(range(n))
    rng.shuffle(shuffled)

    return [
        shuffled[(shuffled.index(j) + 1) % n] for j in range(n)
    ]


def simple_cycle(n: int, seed: int) -> list[int]:
    return [
        (i + 1) % n for i in range(n)
    ]


def simple_cycle_backwards(n: int, seed: int) -> list[int]:
    return [
        (i - 1) % n for i in range(n)
    ]