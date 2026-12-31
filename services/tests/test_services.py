import pytest

from domain_model import model
from infrastructure import repositories
from services import services


def test_commits():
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


def test_returns_sessionid():
    user = model.User(
        user_id=1,
        username='user'
    )
    session_id = 'test'
    repository = repositories.FakeSessionRepository()
    databaseSession = repositories.FakeSession()
    
    committed_session_id = services.create_session(
        session_id=session_id, 
        owner=user, 
        repo=repository, 
        databaseSession=databaseSession
    )

    assert session_id == committed_session_id


def test_raises_for_duplicate_sessionid():
    user = model.User(
        user_id=1,
        username='user'
    )
    session_id = 'test'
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
