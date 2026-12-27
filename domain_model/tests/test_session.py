from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, User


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


def test_in_progress_session_initialization(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.matcher == testMatcher
    assert session.participants == {owner, user}


def test_finished_session_initialization(owner: User, testMatcher: Matcher):
    user = User(user_id=1, username="user")
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        participants={user},
        matcher=testMatcher,
    )

    assert session.session_id == "test_session"
    assert session.owner == owner
    assert session.matcher == testMatcher
    assert session.participants == {owner, user}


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
    assert "not_a_user" not in session.participants