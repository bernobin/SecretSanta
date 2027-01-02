import pytest

from domain_model import model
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
    user2 = model.User(
        user_id=2,
        username='user2'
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
            owner=user2, 
            repo=repository, 
            databaseSession=databaseSession
        )