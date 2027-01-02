from apps.types import SessionPatchRequest
from domain_model import model
from domain_model.constants import SessionState
from domain_model.types import Session
from infrastructure import repositories, types


class InvalidSession(Exception):
    pass

class Unauthorized(Exception):
    pass


def create_session(
    session_id: str, 
    owner: model.User,
    repo: repositories.AbstractSessionRepository, 
    databaseSession: types.CommitableSession
) -> Session:
    session = model.SessionNew(
        session_id=session_id,
        owner=owner
    )

    if repo.get(session_id=session_id) is not None:
        raise InvalidSession(f"Invalid Session with id: {session.session_id}")

    repo.add(session=session)
    databaseSession.commit()

    return session


def retrieve_session(
    session_id: str,
    repository: repositories.AbstractSessionRepository
) -> Session:
    session = repository.get(session_id=session_id)

    if (session is None):
        raise InvalidSession(f"Session with id: {session_id} does not exist")

    return session


def retrieve_all_sessions(
    repository: repositories.AbstractSessionRepository
) -> list[Session]:
    return repository.list()


def update_session(
    session_id: str,
    user: model.User,
    payload: SessionPatchRequest,
    repository: repositories.AbstractSessionRepository,
    shuffler_registry: model.ShufflerRegistry,
    database_session: types.CommitableSession
) -> Session:
    session = repository.get(session_id=session_id)

    if session is None:
        raise InvalidSession(f"Session with id: {session_id} does not exist")

    if session.owner.user_id != user.user_id:
        raise Unauthorized(f"Only {session.owner.username} can modify session {session_id}")

    if payload.state == SessionState.RUNNING:
        if payload.algorithm is None:
            raise InvalidSession(f"Cannot start session {session_id} without a algorithm")

        matcher = model.Matcher(identifier=payload.algorithm, registry=shuffler_registry )
        session = session.start(matcher=matcher, seed=1)
        repository.add(session=session)

    if payload.state == SessionState.FINISHED:
        session.finish()
        repository.add(session=session)

    database_session.commit()

    return session