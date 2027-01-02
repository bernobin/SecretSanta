from apps.types import SessionPatchRequest
from domain_model import model
from domain_model.constants import SessionState
from domain_model.types import Session
from infrastructure import repositories, types


class InvalidSession(Exception):
    pass

class Unauthorized(Exception):
    pass

class UserNotFound(Exception):
    pass

class SessionNotFound(Exception):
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

    existing_session = repo.get(session_id=session_id)
    if existing_session is not None and existing_session != session:
        raise InvalidSession(f"A session with id: {session.session_id} already exists")

    repo.add(session=session)
    databaseSession.commit()

    return session


def retrieve_session(
    session_id: str,
    repository: repositories.AbstractSessionRepository
) -> Session:
    session = repository.get(session_id=session_id)

    if (session is None):
        raise SessionNotFound(f"Session with id: {session_id} does not exist")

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
    session = retrieve_session(
        session_id=session_id,
        repository=repository
    )

    if session.owner.user_id != user.user_id:
        raise Unauthorized(f"Only {session.owner.username} can modify session {session_id}")

    if payload.state == SessionState.RUNNING:
        if payload.algorithm is None:
            raise InvalidSession(f"Cannot start session {session_id} without a algorithm")

        matcher = model.Matcher(identifier=payload.algorithm, registry=shuffler_registry )
        session = session.start(matcher=matcher, seed=1)
        repository.add(session=session)

    if payload.state == SessionState.FINISHED:
        session = session.finish()
        repository.add(session=session)

    database_session.commit()

    return session


def retrieve_participant_of_session(
    session_id: str,
    user_id: int,
    repository: repositories.AbstractSessionRepository
) -> model.User:
    session = retrieve_session(
        session_id=session_id,
        repository=repository,
    )

    for user in session:
        if user.user_id == user_id:
            return user

    raise UserNotFound(f"User with id {user_id} is not a participant of session with id {session_id}")


def add_participant_to_session(
    session_id: str,
    user: model.User,
    repository: repositories.AbstractSessionRepository,
    db_session: types.CommitableSession
) -> model.User:
    session = retrieve_session(
        session_id=session_id,
        repository=repository,
    )

    session = session.add_participant(user=user)
    repository.add(session=session)

    db_session.commit()

    return user


def remove_participant_from_session(
    session_id: str,
    user: model.User,
    repository: repositories.AbstractSessionRepository,
    db_session: types.CommitableSession
) -> None:
    session = retrieve_session(
        session_id=session_id,
        repository=repository,
    )

    session = session.remove_participant(user=user)
    repository.add(session=session)

    db_session.commit()