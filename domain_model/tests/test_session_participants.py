import pytest

from domain_model.exceptions import CannotModifyParticipants
from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, User


def test_owner_cannot_leave_session_new(owner: User):
    session = SessionNew(
        session_id="test_session", 
        owner=owner
    )
    
    session = session.remove_participant(owner)

    assert owner in session

    
def test_owner_cannot_leave_session_running(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner,
        participants={user},
        matcher=testMatcher
    )
    
    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(owner)

    
def test_owner_cannot_leave_session_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner,
        participants={user},
        matcher=testMatcher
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


def test_user_cannot_join_session_running(owner: User, testMatcher: Matcher):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=2, username="user2")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner,
        participants={user1},
        matcher=testMatcher
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.add_participant(user2)


def test_user_cannot_join_session_finished(owner: User, testMatcher: Matcher):
    user1 = User(user_id=1, username="user")
    user2 = User(user_id=2, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner,
        participants={user1},
        matcher=testMatcher
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.add_participant(user2)


def test_user_can_leave_session_new(owner: User):
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session", 
        owner=owner, 
        participants={user}
    )
    
    session = session.remove_participant(user)

    assert user not in session


def test_user_cannot_leave_session_running(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session", 
        owner=owner, 
        matcher=testMatcher,
        participants={user}
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(user)


def test_user_cannot_leave_session_finished(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session", 
        owner=owner, 
        matcher=testMatcher,
        participants={user}
    )

    with pytest.raises(CannotModifyParticipants):
        session = session.remove_participant(user)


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

    assert {participant.user_id for participant in session.participants} == {owner.user_id, user2.user_id}
    assert {participant.username for participant in session.participants} == {"owner", "user2"}


def test_same_user_leaves_session_new_with_new_name(owner: User):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user1},
    )

    session = session.remove_participant(user2)

    assert {participant.user_id for participant in session.participants} == {owner.user_id}


def test_owner_leaves_session_new_with_new_name():
    owner1 = User(user_id=1, username="owner1")
    owner2 = User(user_id=1, username="owner2")
    session = SessionNew(
        session_id="test_session", 
        owner=owner1
    )

    session = session.remove_participant(owner2)

    assert owner1 in session
