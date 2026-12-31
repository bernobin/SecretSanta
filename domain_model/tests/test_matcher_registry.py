from domain_model.model import Matcher, ShufflerRegistry
from domain_model.types import Shuffler


def test_get_returns_algorithm_for_registered_key(testMatcher: Matcher):
    registry = ShufflerRegistry({
        "testMatcher": testMatcher.algorithm,
    })

    matcher = registry.get("testMatcher")

    assert isinstance(matcher, Shuffler)


# def test_get_returns_matcher_with_correct_algorithm():
#     registry = ShufflerRegistry({
#         "first": first_shuffler,
#         "second": second_shuffler,
#     })

#     first = registry.get("first", 42)
#     second = registry.get("second", 42)

#     assert first.algorithm is first_shuffler
#     assert second.algorithm is second_shuffler


# def 