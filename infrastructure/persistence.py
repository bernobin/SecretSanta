from enum import Enum

from dataclasses import dataclass

from domain_model.model import Matcher, SessionFinished, SessionNew, SessionRunning, ShufflerRegistry, User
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


class UserMapper():
    def to_database(self, user: User) -> DatabaseUser:
        database_user = DatabaseUser()
        database_user.user_id = user.user_id
        database_user.username = user.username

        return database_user

    def to_domain(self, database_user: DatabaseUser) -> User:
        return User(user_id=database_user.user_id, username=database_user.username)


class DatabaseSession:
    session_id: str
    owner_id: int
    state: str
    algorithm_seed: int | None
    algorithm_name: str | None

    owner: DatabaseUser
    participants: set[DatabaseUser]


@dataclass(frozen=True)
class SessionMapper():
    registry: ShufflerRegistry
    userMapper: UserMapper = UserMapper()

    def to_database(self, session: Session) -> DatabaseSession:
        owner = self.userMapper.to_database(user=session.owner)

        database_session = DatabaseSession()
        database_session.session_id = session.session_id
        database_session.owner = owner
        database_session.algorithm_seed = session.seed if session.matcher is not None else None
        database_session.algorithm_name = session.matcher.identifier if session.matcher is not None else None
        database_session.participants = {self.userMapper.to_database(p) for p in session.participants if p != session.owner}.union({owner})

        if isinstance(session, SessionNew):
            database_session.state = SessionState.NEW
        elif isinstance(session, SessionRunning):
            database_session.state = SessionState.RUNNING
        elif isinstance(session, SessionFinished):
            database_session.state = SessionState.FINISHED
        else:
            raise TypeError(f"Unsupported session type: {type(session)}")

        return database_session

    def to_domain(self, database_session: DatabaseSession) -> Session:
        owner = self.userMapper.to_domain(database_session.owner)
        participants = {self.userMapper.to_domain(p) for p in database_session.participants}

        match database_session.state:
            case SessionState.NEW:
                return SessionNew(
                    session_id=database_session.session_id,
                    owner=owner,
                    participants=participants
                )
            case SessionState.RUNNING:
                if (database_session.algorithm_seed is None or database_session.algorithm_name is None):
                    raise ValueError("invalid session database state")

                return SessionRunning(
                    session_id=database_session.session_id,
                    owner=owner,
                    participants=participants,
                    matcher=Matcher(identifier=database_session.algorithm_name, registry=self.registry),
                    seed=database_session.algorithm_seed
                )
            case SessionState.FINISHED:
                if (database_session.algorithm_seed is None or database_session.algorithm_name is None):
                    raise ValueError("invalid session database state")
                
                return SessionFinished(
                    session_id=database_session.session_id,
                    owner=owner,
                    participants=participants,
                    matcher=Matcher(identifier=database_session.algorithm_name, registry=self.registry),
                    seed=database_session.algorithm_seed
                )
            case _:
                raise ValueError(f"Unknown session state: {database_session.state}")