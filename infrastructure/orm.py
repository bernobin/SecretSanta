from sqlalchemy import (
    Column,
    Engine,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
)
from sqlalchemy.orm import registry, relationship

from infrastructure.persistence import DatabaseSession, DatabaseUser

metadata = MetaData()

users = Table(
    "users",
    metadata,
    Column("user_id", Integer, primary_key=True),
    Column("username", String(255), nullable=False),
)

sessions = Table(
    "sessions",
    metadata,
    Column("session_id", String(255), primary_key=True),
    Column("owner_id", Integer, ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False),
    Column("state", String(50), nullable=False),
    Column("algorithm_seed", Integer, nullable=True),
    Column("algorithm_name", String(255), nullable=True),

)

participants = Table(
    "participants",
    metadata,
    Column("session_id", String(255), ForeignKey("sessions.session_id", ondelete="RESTRICT"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.user_id", ondelete="RESTRICT"), primary_key=True),
)


mapper_registry = registry(metadata=metadata)


def start_mappers():
    mapper_registry.map_imperatively(
        DatabaseUser,
        users,
    )
    mapper_registry.map_imperatively(
        DatabaseSession,
        sessions,
        properties={
            "owner": relationship(DatabaseUser),
            "participants": relationship(DatabaseUser, secondary=participants, collection_class=set)
        }
    )


def initialize_database(engine: Engine) -> None:
    metadata.create_all(engine)
