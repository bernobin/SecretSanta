import pytest

from domain_model.exceptions import InvalidShufflerFunction
from domain_model.model import ShufflerRegistry
from domain_model.types import Shuffler


def test_initialization_of_shuffler_registry(shuffler: Shuffler):
    registry = ShufflerRegistry({
        "testMatcher": shuffler,
    })

    assert isinstance(registry, ShufflerRegistry)


def test_get_returns_algorithm_for_registered_key(shuffler: Shuffler):
    registry = ShufflerRegistry({
        "test": shuffler,
    })

    retrieved_shuffler = registry.get('test')

    assert retrieved_shuffler is shuffler


def test_register_registers_algorithm(shuffler: Shuffler):
    registry = ShufflerRegistry()

    registry.register(identifier='test', algorithm=shuffler)

    retrieved_shuffler = registry.get('test')

    assert retrieved_shuffler is shuffler


def test_registry_raises_for_unregistered_algorithm():
    registry = ShufflerRegistry()

    with pytest.raises(InvalidShufflerFunction):
        registry.get('unknown')