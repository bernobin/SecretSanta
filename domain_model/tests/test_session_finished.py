import pytest

from domain_model.exceptions import CannotModifyParticipants, InvalidSessionStateTransition
from domain_model.model import Matcher, SessionFinished, User


def test_finished_session_initialization(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.matcher == testMatcher
    assert session.participants == {owner, user}
    assert session.seed == 1


def test_session_finished_raises_exception_when_started(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.start(testMatcher, 1)


def test_session_finished_raises_exception_when_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.finish()

    
def test_owner_cannot_leave_session_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(owner)


def test_user_cannot_join_session_finished(owner: User, testMatcher: Matcher):
    user1 = User(user_id=1, username="user")
    user2 = User(user_id=2, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner,
        participants={user1},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.add_participant(user2)


def test_user_cannot_leave_session_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner, 
        matcher=testMatcher,
        participants={user},
        seed=1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(user)