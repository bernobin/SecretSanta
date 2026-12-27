from domain_model.model import User


def test_shuffler(n: int) -> list[int]:
    return [n - 1] + list(range(n - 1))


# Shared fixtures

import pytest


@pytest.fixture
def owner():
    return User(user_id=0, username="owner")

