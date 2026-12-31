import pytest

from domain_model.exceptions import CannotModifyParticipants, InvalidSessionStateTransition
from domain_model.model import Matcher, SessionFinished, SessionRunning, User


def test_in_progress_session_initialization(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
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


def test_session_running_raises_exception_when_started(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.start(testMatcher, 1)


def test_finish_session_changes_state_to_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )

    session = session.finish()

    assert isinstance(session, SessionFinished)


def test_assignments_for_mock_shuffler(owner: User, testMatcher: Matcher):
    user1 = User(user_id=2, username="user1")
    user2 = User(user_id=3, username="user2")

    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user1, user2},
        matcher=testMatcher,
        seed=1
    )

    assert session.assignments is not None
    assert session.assignments[owner] == user2
    assert session.assignments[user1] == owner
    assert session.assignments[user2] == user1


    
def test_owner_cannot_leave_session_running(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner,
        participants={user},
        matcher=testMatcher,
        seed=1
    )
    
    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(owner)


def test_user_cannot_join_session_running(owner: User, testMatcher: Matcher):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=2, username="user2")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner,
        participants={user1},
        matcher=testMatcher,
        seed=1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.add_participant(user2)


def test_user_cannot_leave_session_running(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner, 
        matcher=testMatcher,
        participants={user},
        seed=1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(user)