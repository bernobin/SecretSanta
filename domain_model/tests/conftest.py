from domain_model.model import Matcher, User



# Shared fixtures

import pytest


@pytest.fixture
def owner():
    return User(user_id=0, username="owner")


@pytest.fixture
def testMatcher():
    def test_shuffler(n: int, seed: int) -> list[int]:
        return [n - 1] + list(range(n - 1))
    
    return Matcher(seed=42, algorithm=test_shuffler)