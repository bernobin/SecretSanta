import pytest

from domain_model.exceptions import InvalidSessionStateTransition
from domain_model.model import SESSION_STATE, Matcher, Session, User

def test_start_session_requires_at_least_two_participants(owner: User, testMatcher: Matcher):
    session = Session(
        session_id="test_session",
        owner=owner,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.start_session(testMatcher)


def test_start_session_changes_state_to_in_progress(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session = session.start_session(testMatcher)

    assert session.state == SESSION_STATE.IN_PROGRESS


def test_start_session_sets_shuffler_function(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )

    session = session.start_session(testMatcher)

    assert session.matcher == testMatcher


@pytest.mark.parametrize(
    "state",
    [SESSION_STATE.IN_PROGRESS, SESSION_STATE.FINISHED],
)
def test_start_session_requires_new_state(owner: User, testMatcher: Matcher, state: SESSION_STATE):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
        state=state,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session.start_session(testMatcher)


def test_finish_session_changes_state_to_finished(owner: User):
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.IN_PROGRESS,
    )

    session = session.finish_session()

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


def test_assignments_for_mock_shuffler(owner: User, testMatcher: Matcher):
    user1 = User(user_id=2, username="user1")
    user2 = User(user_id=3, username="user2")

    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user1, user2},
    )

    session = session.start_session(testMatcher)

    assert session.assignments is not None
    assert session.assignments[owner] == user2
    assert session.assignments[user1] == owner
    assert session.assignments[user2] == user1

