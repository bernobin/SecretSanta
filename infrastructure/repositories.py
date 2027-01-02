from abc import ABC, abstractmethod
from typing import Optional
from sqlalchemy.orm import Session as SQLAlchemySession

from domain_model.types import Session
from infrastructure.persistence import DatabaseSession, SessionMapper


class AbstractSessionRepository(ABC):

    @abstractmethod
    def add(self, session: Session) -> None:
        ...

    @abstractmethod
    def get(self, session_id: str) -> Session | None:
        ...

    @abstractmethod
    def list(self) -> list[Session]:
        ...


class SqlAlchemySessionRepository(AbstractSessionRepository):

    def __init__(self, session: SQLAlchemySession, mapper: SessionMapper):
        self.session = session
        self.mapper = mapper

    def add(self, session: Session):
        database_session = self.mapper.to_database(session=session)

        database_session.owner = self.session.merge(database_session.owner)
        database_session.participants = { self.session.merge(p) for p in database_session.participants}

        self.session.merge(database_session)

    def get(self, session_id: str):
        database_session = self.session.get(DatabaseSession, session_id)

        if database_session is None:
            return None

        return self.mapper.to_domain(database_session=database_session)

    def list(self):
        database_sessions = self.session.query(DatabaseSession).all()

        return [self.mapper.to_domain(s) for s in database_sessions]


class FakeSession():
    committed: bool = False

    def commit(self):
        self.committed = True


class FakeSessionRepository(AbstractSessionRepository):

    def __init__(self, sessions: Optional[list[Session]] = None) -> None:
        self.sessions: dict[str, Session] = {}

        if sessions is not None:
            for session in sessions:
                self.sessions[session.session_id] = session
        

    def add(self, session: Session):
        self.sessions[session.session_id] = session

    def get(self, session_id: str):
        if (session_id in self.sessions.keys()):
            return self.sessions[session_id]

        return None

    def list(self):
        return [self.sessions[key] for key in self.sessions]