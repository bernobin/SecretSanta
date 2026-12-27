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