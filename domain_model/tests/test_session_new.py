import pytest

from domain_model.exceptions import CannotModifyParticipants, InvalidSessionStateTransition
from domain_model.model import Matcher, SessionNew, SessionRunning, User
from domain_model.types import Session


def test_session_initialization(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.matcher is None
    assert session.participants == {owner, user}

    
def test_session_new_implements_session_protocol(owner: User):
    session = SessionNew(
        session_id="test_session",
        owner=owner
    )

    assert isinstance(session, Session)


def test_assignments_for_new_session_is_none(owner: User):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )

    assert session.assignments is None


def test_participants_property_returns_copy(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )

    participants_copy = session.participants
    if (isinstance(participants_copy, set)):
        participants_copy.remove(user)

    assert user in session.participants


def test_session_contains_no_non_users(owner: User):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )

    assert "owner" not in session.participants
    assert 0 not in session.participants


def test_owner_cannot_leave_session_new(owner: User):
    session = SessionNew(
        session_id="test_session", 
        owner=owner
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(owner)


def test_user_can_join_session_new(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner
    )
    
    session = session.add_participant(user)

    assert user in session


def test_user_can_leave_session_new(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )
    
    session = session.remove_participant(user)

    assert user not in session


def test_user_join_is_idempotent(owner: User):
    session = SessionNew(
        session_id="test_session", 
        owner=owner
    )
    
    session = session.add_participant(owner)

    assert owner in session
    assert len(session.participants) == 1


def test_user_leave_is_idempotent(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner
    )

    session = session.remove_participant(user)

    assert user not in session


def test_same_user_joins_session_new_with_new_name(owner: User):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")
    session = SessionNew(
        session_id="test_session", 
        owner=owner, 
        participants={user1}
    )

    session = session.add_participant(user2)

    assert {participant.user_id for participant in session} == {owner.user_id, user2.user_id}
    assert {participant.username for participant in session} == {"owner", "user2"}


def test_same_user_leaves_session_new_with_new_name(owner: User):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user1},
    )

    session = session.remove_participant(user2)

    assert {participant.user_id for participant in session} == {owner.user_id}


def test_owner_leaves_session_new_with_new_name():
    owner1 = User(user_id=1, username="owner1")
    owner2 = User(user_id=1, username="owner2")
    session = SessionNew(
        session_id="test_session", 
        owner=owner1
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(owner2)


def test_start_session_requires_at_least_two_participants(owner: User, TestMatcher: Matcher):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.start(TestMatcher, 1)


def test_session_new_changes_to_session_running_after_start(owner: User, TestMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session = session.start(TestMatcher, 1)

    assert isinstance(session, SessionRunning)


def test_started_session_is_the_same_as_before(owner: User, TestMatcher: Matcher):
    user = User(user_id=1, username="user")
    session_new = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session_running = session_new.start(TestMatcher, 1)

    assert session_new == session_running
    assert session_new is not session_running


def test_started_session_hashes_the_same_as_before(owner: User, TestMatcher: Matcher):
    user = User(user_id=1, username="user")
    session_new = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session_running = session_new.start(TestMatcher, 1)

    assert hash(session_new) == hash(session_running)


def test_started_sessions_has_same_participants_as_before(owner: User, TestMatcher: Matcher):
    user = User(user_id=1, username="user")
    session_new = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )
    
    session_running = session_new.start(TestMatcher, 1)

    assert {p for p in session_new} == {p for p in session_running}


def test_start_session_sets_shuffler_function(owner: User, TestMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )

    session = session.start(TestMatcher, 1)

    assert session.matcher == TestMatcher


def test_session_new_raises_exception_when_finished(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user},
    )

    with pytest.raises(InvalidSessionStateTransition):
        session = session.finish()