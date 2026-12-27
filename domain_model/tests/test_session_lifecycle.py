import pytest

from domain_model.exceptions import InvalidSessionStateTransition
from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, User

def test_start_session_requires_at_least_two_participants(owner: User, testMatcher: Matcher):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.start(testMatcher)


def test_session_new_changes_to_session_running_after_start(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session = session.start(testMatcher)

    assert isinstance(session, SessionRunning)


def test_session_running_raises_exception_when_started(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.start(testMatcher)


def test_session_finished_raises_exception_when_started(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.start(testMatcher)


def test_start_session_sets_shuffler_function(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )

    session = session.start(testMatcher)

    assert session.matcher == testMatcher


def test_finish_session_changes_state_to_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher
    )

    session = session.finish()

    assert isinstance(session, SessionFinished)


def test_session_new_raises_exception_when_finished(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.finish()


def test_session_finished_raises_exception_when_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.finish()


def test_assignments_for_mock_shuffler(owner: User, testMatcher: Matcher):
    user1 = User(user_id=2, username="user1")
    user2 = User(user_id=3, username="user2")

    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user1, user2},
        matcher=testMatcher
    )

    assert session.assignments is not None
    assert session.assignments[owner] == user2
    assert session.assignments[user1] == owner
    assert session.assignments[user2] == user1

