import random

import pytest

from domain_model.exceptions import InvalidShufflerFunction
from domain_model.model import Matcher, ShufflerRegistry, User
from domain_model.types import Shuffler


def trivial_shuffler(n: int, seed: int) -> list[int]:
    return list(range(n))


def short_shuffler(n: int, seed: int) -> list[int]:
    return [1, 0]


def constant_shuffler(n: int, seed: int) -> list[int]:
    return [0] * n


def negative_shuffler(n: int, seed: int) -> list[int]:
    return [-1] * n


def random_shuffler(n: int, seed: int) -> list[int]:
    shuffled = list(range(n))
    random.shuffle(shuffled)

    return [
        shuffled[(shuffled.index(j) + 1) % n] for j in range(n)
    ]


@pytest.mark.parametrize(
    "invalid_shuffler",
    [
        trivial_shuffler,
        short_shuffler,
        constant_shuffler,
        negative_shuffler,
        random_shuffler,
    ],
    ids=[
        "trivial",
        "short",
        "constant",
        "negative",
        "random",
    ],
)
def test_invalid_shufflers_are_rejected(invalid_shuffler: Shuffler):
    participants=[
        User(user_id=1, username="user1"),
        User(user_id=2, username="user2"),
        User(user_id=3, username="user3"),
    ]
    registry = ShufflerRegistry({
        'test': invalid_shuffler
    })
    matcher = Matcher(identifier='test', registry=registry)

    with pytest.raises(InvalidShufflerFunction):
        matcher.validate(participants=participants, seed=42)



def simple_cycle(n: int, seed: int) -> list[int]:
    return [
        (i + 1) % n for i in range(n)
    ]


def simple_cycle_backwards(n: int, seed: int) -> list[int]:
    return [
        (i - 1) % n for i in range(n)
    ]


def random_cycle(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)

    shuffled = list(range(n))
    rng.shuffle(shuffled)

    return [
        shuffled[(shuffled.index(j) + 1) % n] for j in range(n)
    ]


@pytest.mark.parametrize(
    "valid_shuffler",
    [
        simple_cycle,
        simple_cycle_backwards,
        random_cycle,
    ],
    ids=[
        "cycle_forward",
        "cycle_backwards",
        "cycle_random"
    ],
)
def test_valid_shufflers_pass(valid_shuffler: Shuffler):
    participants=[
        User(user_id=1, username="user1"),
        User(user_id=2, username="user2"),
        User(user_id=3, username="user3"),
    ]
    registry = ShufflerRegistry({
        'test': valid_shuffler
    })
    matcher = Matcher(identifier='test', registry=registry)

    assert matcher.validate(participants=participants, seed=42) == None