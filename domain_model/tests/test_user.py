import pytest

from domain_model.model import User


def test_users_with_same_id_are_equal():
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")

    assert user1 == user2


def test_users_with_different_ids_are_not_equal():
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=2, username="user1")

    assert user1 != user2


def test_users_with_same_id_have_same_hash():
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")

    assert hash(user1) == hash(user2)


def test_users_are_ordered_by_user_id():
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=2, username="user2")

    assert user1 < user2
    assert user2 > user1


def test_user_lt_other_raises_type_error():
    user = User(user_id=1, username="user1")
    other = 1

    with pytest.raises(TypeError):
        assert user < other


def test_user_gt_other_raises_type_error():
    user = User(user_id=1, username="user1")
    other = 1

    with pytest.raises(TypeError):
        assert user > other
