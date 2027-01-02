import pytest

from sqlalchemy import create_engine, inspect, insert, select
from sqlalchemy.orm import Session as SQLAlchemySession

from domain_model.constants import SessionState
from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, ShufflerRegistry, User
from infrastructure.orm import initialize_database, users, sessions, participants
from infrastructure.persistence import DatabaseSession, DatabaseUser, SessionMapper, UserMapper
from infrastructure.repositories import SqlAlchemySessionRepository


def test_initialize_database_creates_tables_and_is_idempotent():
    engine = create_engine("sqlite:///:memory:")
    try:
        initialize_database(engine)
        initialize_database(engine)

        assert set(inspect(engine).get_table_names()) == {
            "users",
            "sessions",
            "participants",
        }
    finally:
        engine.dispose()


def test_relationship_session_owner(configure_mappers: None):
    user = DatabaseUser()
    user.user_id = 1
    user.username = "alice"

    session = DatabaseSession()
    session.session_id = "abc"
    session.state = SessionState.NEW
    session.owner = user
    session.participants = {user}

    assert session.owner.username == "alice"
    assert user in session.participants


def test_user_serialization_roundtrip():
    user = User(user_id=1, username="alice")
    mapper = UserMapper()

    database_user = mapper.to_database(user)
    reconstructed_user = mapper.to_domain(database_user)

    assert reconstructed_user == user
    assert reconstructed_user is not user

def test_new_session_serialization_roundtrip(owner: User, registry: ShufflerRegistry):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session=session)
    reconstructed_session = mapper.to_domain(database_session=database_session)

    assert reconstructed_session == session
    assert reconstructed_session is not session


def test_running_session_serialization_roundtrip(owner: User, registry: ShufflerRegistry):
    user = User(user_id=1, username="alice")
    matcher = Matcher(identifier='test', registry=registry)
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        matcher=matcher,
        participants={user},
        seed=1
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session=session)
    reconstructed_session = mapper.to_domain(database_session=database_session)

    assert reconstructed_session == session
    assert reconstructed_session is not session


def test_finished_session_serialization_roundtrip(owner: User, registry: ShufflerRegistry):
    user = User(user_id=1, username="alice")
    matcher = Matcher(identifier='test', registry=registry)
    session = SessionFinished(
        session_id="test_session",
        owner=owner,
        matcher=matcher,
        participants={user},
        seed=1
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session=session)
    reconstructed_session = mapper.to_domain(database_session=database_session)

    assert reconstructed_session == session
    assert reconstructed_session is not session


def test_owner_appears_in_participants(owner: User, registry: ShufflerRegistry):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session=session)
    database_owner = database_session.owner

    assert database_owner in database_session.participants


def test_seed_serilaization_roundtrip(owner: User, registry: ShufflerRegistry):
    user = User(user_id=1, username="alice")
    matcher = Matcher(identifier='test', registry=registry)
    session = SessionRunning(
        session_id="test_session",
        owner=owner,
        matcher=matcher,
        participants={user},
        seed=1
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session=session)
    reconstructed_session = mapper.to_domain(database_session=database_session)

    assert reconstructed_session.matcher is not None
    assert session.seed == reconstructed_session.seed


def test_conversion_of_running_session_to_model_without_seed_raises(registry: ShufflerRegistry):
    db_user = DatabaseUser()
    db_user.user_id = 1
    db_user.username = "alice"

    db_session = DatabaseSession()
    db_session.session_id = "test_session"
    db_session.owner = db_user
    db_session.state = SessionState.RUNNING
    db_session.algorithm_name = "test_name"

    mapper = SessionMapper(registry=registry)

    with pytest.raises(ValueError):
        mapper.to_domain(database_session=db_session)

    
def test_conversion_of_running_session_to_model_without_name_raises(registry: ShufflerRegistry):
    db_user = DatabaseUser()
    db_user.user_id = 1
    db_user.username = "alice"

    db_session = DatabaseSession()
    db_session.session_id = "test_session"
    db_session.owner = db_user
    db_session.state = SessionState.RUNNING
    db_session.algorithm_seed = 42

    mapper = SessionMapper(registry=registry)

    with pytest.raises(ValueError):
        mapper.to_domain(database_session=db_session)


def test_unknown_session_state_raises(registry: ShufflerRegistry):
    db_user = DatabaseUser()
    db_user.user_id = 1
    db_user.username = "alice"

    db_session = DatabaseSession()
    db_session.session_id = "test_session"
    db_session.owner = db_user
    db_session.state = "INVALID"
    db_session.algorithm_seed = 42
    db_session.algorithm_name = "test_name"

    mapper = SessionMapper(registry=registry)

    with pytest.raises(ValueError):
        mapper.to_domain(database_session=db_session)


def test_owner_is_same_object_in_participants(owner: User, registry: ShufflerRegistry):
    session = SessionNew(
        session_id="test_session",
        owner=owner,
    )
    mapper = SessionMapper(registry=registry)

    database_session = mapper.to_database(session)

    participant_owner = next(
        p for p in database_session.participants
        if p.user_id == owner.user_id
    )

    assert participant_owner is database_session.owner
    assert len([
        p for p in database_session.participants
        if p.user_id == owner.user_id
    ]) == 1


@pytest.mark.parametrize("state", [
    SessionState.RUNNING,
    SessionState.FINISHED
])
def test_missing_algorithm_seed_raises_for_non_new_state(registry: ShufflerRegistry, state: SessionState):
    db_user = DatabaseUser()
    db_user.user_id = 1
    db_user.username = "alice"

    db_session = DatabaseSession()
    db_session.session_id = "test_session"
    db_session.owner = db_user
    db_session.state = state
    db_session.algorithm_seed = None
    db_session.algorithm_name = "test"

    mapper = SessionMapper(registry=registry)
    
    with pytest.raises(ValueError):
        mapper.to_domain(database_session=db_session)


@pytest.mark.parametrize("state", [
    SessionState.RUNNING,
    SessionState.FINISHED
])
def test_missing_algorithm_name_raises_for_non_new_state(registry: ShufflerRegistry, state: SessionState):
    db_user = DatabaseUser()
    db_user.user_id = 1
    db_user.username = "alice"

    db_session = DatabaseSession()
    db_session.session_id = "test_session"
    db_session.owner = db_user
    db_session.state = state
    db_session.algorithm_seed = 123
    db_session.algorithm_name = None

    mapper = SessionMapper(registry=registry)
    
    with pytest.raises(ValueError):
        mapper.to_domain(database_session=db_session)



def test_adding_new_session(owner: User, sqlalchemy_session: SQLAlchemySession, registry: ShufflerRegistry):
    mapper = SessionMapper(registry=registry)
    repo = SqlAlchemySessionRepository(session=sqlalchemy_session, mapper=mapper)
    user = User(user_id=1, username="user")
    session = SessionNew(
        session_id="test_session",
        owner=owner,
        participants={user}
    )
    repo.add(session=session)
    sqlalchemy_session.commit()

    rows = sqlalchemy_session.execute(
        select(sessions)
    ).all()
    assert rows == [("test_session", owner.user_id, SessionState.NEW, None, None)]


def test_get_new_session(owner: User, sqlalchemy_session: SQLAlchemySession, registry: ShufflerRegistry):
    mapper = SessionMapper(registry=registry)
    repo = SqlAlchemySessionRepository(session=sqlalchemy_session, mapper=mapper)
    alice = User(user_id=1, username="alice")
    sqlalchemy_session.execute(
        insert(users),
        [
            {"user_id": owner.user_id, "username": owner.username},
            {"user_id": alice.user_id, "username": alice.username},
        ],
    )
    sqlalchemy_session.execute(
        insert(sessions),
        {
            "session_id": "new_session",
            "owner_id": owner.user_id,
            "state": SessionState.NEW,
            "algorithm_seed": None,
            "algorithm_name": None,
        },
    )
    sqlalchemy_session.execute(
        insert(participants),
        [
            {"session_id": "new_session", "user_id": owner.user_id},
            {"session_id": "new_session", "user_id": alice.user_id},
        ],
    )
    sqlalchemy_session.commit()

    retrieved = repo.get("new_session")

    expected = SessionNew(
        session_id="new_session",
        owner=owner,
        participants={alice},
    )

    assert isinstance(retrieved, SessionNew)
    assert retrieved == expected
    assert retrieved.owner == expected.owner
    assert retrieved.participants == expected.participants


def test_get_nonexistent_session(sqlalchemy_session: SQLAlchemySession, registry: ShufflerRegistry):
    mapper = SessionMapper(registry=registry)
    repo = SqlAlchemySessionRepository(session=sqlalchemy_session, mapper=mapper)

    retrieved = repo.get("does_not_exist")

    assert retrieved is None


def test_list_empty_repository(sqlalchemy_session: SQLAlchemySession, registry: ShufflerRegistry):
    mapper = SessionMapper(registry=registry)
    repo = SqlAlchemySessionRepository(session=sqlalchemy_session, mapper=mapper)

    assert repo.list() == []