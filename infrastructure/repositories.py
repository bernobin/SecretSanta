from abc import ABC, abstractmethod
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

    def add(self, session: Session) -> None:
        database_session = self.mapper.to_database(session=session)
        self.session.add(database_session)

    def get(self, session_id: str) -> Session | None:
        database_session = self.session.get(DatabaseSession, session_id)

        if database_session is None:
            return None

        return self.mapper.to_domain(database_session=database_session)

    def list(self) -> list[Session]:
        database_sessions = self.session.query(DatabaseSession).all()

        return [self.mapper.to_domain(s) for s in database_sessions]