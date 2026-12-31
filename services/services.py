from domain_model import model
from infrastructure import repositories, types


class InvalidSession(Exception):
    pass


def create_session(
    session_id: str, 
    owner: model.User,
    repo: repositories.AbstractSessionRepository, 
    databaseSession: types.DatabaseSession
) -> str:
    session = model.SessionNew(
        session_id=session_id,
        owner=owner
    )

    sessions = repo.list()
    if session in sessions:
        raise InvalidSession(f"Invalid Session with id: {session.session_id}")

    repo.add(session=session)
    databaseSession.commit()

    return session_id

