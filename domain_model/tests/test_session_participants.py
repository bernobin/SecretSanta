import pytest

from domain_model.exceptions import CannotModifyOwner, CannotModifyParticipants
from domain_model.model import SESSION_STATE, Session, User


def test_owner_cannot_leave_session(owner: User):
    session = Session(session_id="test_session", owner=owner)
    with pytest.raises(CannotModifyOwner):
        session.remove_participant(owner)


def test_user_can_join_session(owner: User):
    user = User(user_id=1, username="user")
    session = Session(session_id="test_session", owner=owner)
    
    session = session.add_participant(user)

    assert user in session


def test_user_can_leave_session(owner: User):
    user = User(user_id=1, username="user")
    session = Session(session_id="test_session", owner=owner, participants={user})
    
    session = session.remove_participant(user)

    assert user not in session


def test_user_join_is_idempotent(owner: User):
    session = Session(session_id="test_session", owner=owner)
    
    session = session.add_participant(owner)

    assert owner in session
    assert len(session.participants) == 1


def test_user_leave_is_idempotent(owner: User):
    user = User(user_id=1, username="user")
    session = Session(session_id="test_session", owner=owner)

    session = session.remove_participant(user)

    assert user not in session


@pytest.mark.parametrize(
    "state",
    [SESSION_STATE.IN_PROGRESS, SESSION_STATE.FINISHED],
)
def test_user_cannot_join_non_new_session(owner: User, state: SESSION_STATE):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        state=state,
    )

    with pytest.raises(CannotModifyParticipants):
        session.add_participant(user)


@pytest.mark.parametrize(
    "state",
    [SESSION_STATE.IN_PROGRESS, SESSION_STATE.FINISHED],
)
def test_user_cannot_leave_non_new_session(owner: User, state: SESSION_STATE):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
        state=state,
    )

    with pytest.raises(CannotModifyParticipants):
        session.remove_participant(user)


def test_same_user_joins_with_new_name(owner: User):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")
    session = Session(session_id="test_session", owner=owner, participants={user1})

    session = session.add_participant(user2)

    assert {participant.user_id for participant in session.participants} == {owner.user_id, user2.user_id}
    assert {participant.username for participant in session.participants} == {"owner", "user2"}


def test_same_user_leaves_with_new_name(owner: User):
    user1 = User(user_id=1, username="user1")
    user2 = User(user_id=1, username="user2")

    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user1},
    )

    session = session.remove_participant(user2)

    assert {participant.user_id for participant in session.participants} == {owner.user_id}


def test_owner_leaves_with_new_name():
    owner1 = User(user_id=1, username="owner1")
    owner2 = User(user_id=1, username="owner2")

    session = Session(session_id="test_session", owner=owner1)

    with pytest.raises(CannotModifyOwner):
        session.remove_participant(owner2)