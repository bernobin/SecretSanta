from domain_model.model import SESSION_STATE, Session, User
from domain_model.tests.conftest import test_shuffler


def test_session_initialization(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        participants={user},
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.state == SESSION_STATE.NEW
    assert session.shuffler is None
    assert session.participants == {owner, user}


def test_in_progress_session_initialization(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.IN_PROGRESS,
        participants={user},
        shuffler=test_shuffler,
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.state == SESSION_STATE.IN_PROGRESS
    assert session.shuffler == test_shuffler
    assert session.participants == {owner, user}


def test_finished_session_initialization(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.FINISHED,
        participants={user},
        shuffler=test_shuffler,
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.state == SESSION_STATE.FINISHED
    assert session.shuffler == test_shuffler
    assert session.participants == {owner, user}


def test_assignments_for_new_session_is_none(owner: User):
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.NEW,
    )

    assert session.assignments is None


def test_participants_property_returns_copy(owner: User):
    user = User(user_id=1, username="user")
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.NEW,
        participants={user},
    )

    participants_copy = session.participants
    participants_copy.remove(user)

    assert user in session.participants


def test_session_contains_no_non_users(owner: User):
    session = Session(
        session_id="test_session",
        owner=owner,
        state=SESSION_STATE.NEW,
    )
    assert "not_a_user" not in session.participants