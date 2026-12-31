from domain_model.model import Matcher, ShufflerRegistry, User

import pytest

from domain_model.types import Shuffler


@pytest.fixture
def owner():
    return User(user_id=0, username="owner")


@pytest.fixture
def shuffler() -> Shuffler:
    def shuffler(n: int, seed: int) -> list[int]:
        return [
            (i+1)%n for i in range(n)
        ]
    return shuffler

@pytest.fixture
def TestShufflerRegistry(shuffler: Shuffler) -> ShufflerRegistry:
    return ShufflerRegistry({
        'test': shuffler
    })
    

@pytest.fixture
def TestMatcher(TestShufflerRegistry: ShufflerRegistry) -> Matcher:
    return Matcher(
        identifier='test',
        registry=TestShufflerRegistry
    )