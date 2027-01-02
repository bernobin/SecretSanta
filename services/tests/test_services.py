import pytest

from apps.types import SessionPatchRequest
from domain_model import model, shuffling
from domain_model.types import Session
from infrastructure import repositories
from services import services


def test_create_commits():
    user = model.User(
        user_id=1,
        username='user'
    )
    session_id = 'test'
    repository = repositories.FakeSessionRepository()
    databaseSession = repositories.FakeSession()
    
    session_id = services.create_session(
        session_id=session_id, 
        owner=user, 
        repo=repository, 
        databaseSession=databaseSession
    )

    assert databaseSession.committed is True


def test_create_returns_session():
    user = model.User(
        user_id=1,
        username='user'
    )
    session_id = 'test'
    repository = repositories.FakeSessionRepository()
    databaseSession = repositories.FakeSession()
    
    committed_session = services.create_session(
        session_id=session_id, 
        owner=user, 
        repo=repository, 
        databaseSession=databaseSession
    )

    assert isinstance(committed_session, Session)


def test_create_raises_for_duplicate_sessionid():
    session_id = 'test'
    user = model.User(
        user_id=1,
        username='user'
    )
    session = model.SessionNew(
        session_id=session_id,
        owner=user
    )    
    repository = repositories.FakeSessionRepository([session])
    databaseSession = repositories.FakeSession()

    with pytest.raises(services.InvalidSession):
        services.create_session(
            session_id=session_id, 
            owner=user, 
            repo=repository, 
            databaseSession=databaseSession
        )

def test_update_adds_participants():
    session_id = 'test'
    user = model.User(
        user_id=1,
        username="user"
    )
    session = model.SessionNew(
        session_id=session_id,
        owner=user
    )
    repository = repositories.FakeSessionRepository([session])
    databaseSession = repositories.FakeSession()
    user2 = model.User(
        user_id=2,
        username="user2"
    )
    payload=SessionPatchRequest(
        user_id=user2.user_id,
        username=user2.username,
    )
    registry = model.ShufflerRegistry({
        "random_cycle": shuffling.random_cycle
    })

    updated_session = services.update_session(
        session_id=session_id,
        user=user2,
        repository=repository,
        database_session=databaseSession,
        payload=payload,
        shuffler_registry=registry,
    )

    assert updated_session.session_id == session_id
    assert user2 in updated_session.participants