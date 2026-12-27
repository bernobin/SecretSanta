import random

import pytest

from domain_model.exceptions import InvalidShufflerFunction
from domain_model.model import Matcher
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
    indices = list(range(n))
    random.seed(a=seed)
    random.shuffle(indices)
    return indices


@pytest.mark.parametrize(
    "shuffler",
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
def test_invalid_shufflers_are_rejected(shuffler: Shuffler):
    matcher = Matcher(seed=42, algorithm=shuffler)

    with pytest.raises(InvalidShufflerFunction):
        matcher.validate(n=3)