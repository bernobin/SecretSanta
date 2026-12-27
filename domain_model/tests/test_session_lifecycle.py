import random

import pytest

from domain_model.exceptions import InvalidSessionStateTransition, InvalidShufflerFunction
from domain_model.model import SESSION_STATE, Session, User
from domain_model.tests.conftest import test_shuffler
from domain_model.types import Shuffler


def test_start_session_requires_at_least_two_participants(owner: User):
    session = Session(
        session_id="test_session",
        owner=owner,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.start_session(test_shuffler)


def test_start_session_changes_state_to_in_progress(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session.start_session(test_shuffler)

    assert session.state == SESSION_STATE.IN_PROGRESS


def test_start_session_sets_shuffler_function(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )

    session.start_session(test_shuffler)

    assert session.shuffler == test_shuffler


@pytest.mark.parametrize(
    "state",
    [SESSION_STATE.IN_PROGRESS, SESSION_STATE.FINISHED],
)
def test_start_session_requires_new_state(owner: User, state: SESSION_STATE):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
        state=state,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.start_session(test_shuffler)


def test_finish_session_changes_state_to_finished(owner: User):
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.IN_PROGRESS,
    )

    session.finish_session()

    assert session.state == SESSION_STATE.FINISHED


@pytest.mark.parametrize(
    "state",
    [SESSION_STATE.NEW, SESSION_STATE.FINISHED],
)
def test_finish_session_requires_in_progress_state(owner: User, state: SESSION_STATE):
    session = Session(
        session_id="test_session",
        owner=owner,
        state=state
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.finish_session()


def test_assignments_for_mock_shuffler(owner: User):
    user1 = User(user_id=2, username="user1")
    user2 = User(user_id=3, username="user2")

    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user1, user2},
    )

    session.start_session(test_shuffler)

    assert session.assignments is not None
    assert session.assignments[owner] == user2
    assert session.assignments[user1] == owner
    assert session.assignments[user2] == user1


# Shuffler validation


def trivial_shuffler(n: int) -> list[int]:
    return list(range(n))


def short_shuffler(n: int) -> list[int]:
    return [1, 0]


def constant_shuffler(n: int) -> list[int]:
    return [0] * n


def negative_shuffler(n: int) -> list[int]:
    return [-1] * n


def random_shuffler(n: int) -> list[int]:
    indices = list(range(n))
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
def test_invalid_shufflers_are_rejected(owner: User, shuffler: Shuffler):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=2, username="user2")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user1, user2},
    )

    with pytest.raises(InvalidShufflerFunction):
        session.validate_shuffler(shuffler)