from enum import Enum

from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, User
from domain_model.types import Session


class SessionState(str, Enum):
    NEW = "NEW"
    RUNNING = "RUNNING"
    FINISHED = "FINISHED"

    def __str__(self) -> str:
        return str.__str__(self)
    

class DatabaseUser:
    user_id: int
    username: str

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, DatabaseUser):
            return False

        return self.user_id == value.user_id

    def __hash__(self) -> int:
        return hash(self.user_id)


def user_to_database(user: User) -> DatabaseUser:
    database_user = DatabaseUser()
    database_user.user_id = user.user_id
    database_user.username = user.username

    return database_user


def database_to_user(database_user: DatabaseUser) -> User:
    return User(user_id=database_user.user_id, username=database_user.username)


class DatabaseSession:
    session_id: str
    owner_id: int
    state: str
    algorithm_seed: int | None
    algorithm_name: str | None

    owner: DatabaseUser
    participants: set[DatabaseUser]


def id_from_matcher(matcher: Matcher| None) -> str:
    return "todo"


def session_to_database(session: Session) -> DatabaseSession:
    owner = user_to_database(user=session.owner)

    database_session = DatabaseSession()
    database_session.session_id = session.session_id
    database_session.owner = owner
    database_session.algorithm_seed = session.seed if session.matcher is not None else None
    database_session.algorithm_name = id_from_matcher(session.matcher) if session.matcher is not None else None
    database_session.participants = {user_to_database(p) for p in session.participants if p != session.owner}.union({owner})

    if isinstance(session, SessionNew):
        database_session.state = SessionState.NEW
    elif isinstance(session, SessionRunning):
        database_session.state = SessionState.RUNNING
    elif isinstance(session, SessionFinished):
        database_session.state = SessionState.FINISHED
    else:
        raise TypeError(f"Unsupported session type: {type(session)}")

    return database_session


def matcher_from_id(id: str | None,) -> Matcher:
    if (id is None):
        raise ValueError("id is required to construct a matcher")

    def test_shuffler(n: int, seed: int) -> list[int]:
        return [n - 1] + list(range(n - 1))
    return Matcher(algorithm=test_shuffler)


def database_to_session(database_session: DatabaseSession) -> Session:
    owner = database_to_user(database_session.owner)
    participants = {database_to_user(p) for p in database_session.participants}

    match database_session.state:
        case SessionState.NEW:
            return SessionNew(
                session_id=database_session.session_id,
                owner=owner,
                participants=participants
            )
        case SessionState.RUNNING:
            if (database_session.algorithm_seed is None):
                raise ValueError("invalid combination of session seed and state")

            return SessionRunning(
                session_id=database_session.session_id,
                owner=owner,
                participants=participants,
                matcher=matcher_from_id(id=database_session.algorithm_name),
                seed=database_session.algorithm_seed
            )
        case SessionState.FINISHED:
            if (database_session.algorithm_seed is None):
                raise ValueError("invalid combination of session seed and state")
            
            return SessionFinished(
                session_id=database_session.session_id,
                owner=owner,
                participants=participants,
                matcher=matcher_from_id(id=database_session.algorithm_name),
                seed=database_session.algorithm_seed
            )
        case _:
            raise ValueError(f"Unknown session state: {database_session.state}")
