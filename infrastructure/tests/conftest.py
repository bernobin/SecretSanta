from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker

from domain_model.model import ShufflerRegistry, User
from domain_model.types import Shuffler
from infrastructure.orm import metadata, start_mappers

import pytest


@pytest.fixture
def owner():
    return User(user_id=0, username="owner")


@pytest.fixture
def shuffler() -> Shuffler:
    return lambda n, seed: [(i+1)%n for i in range(n)]


@pytest.fixture
def registry(shuffler: Shuffler) -> ShufflerRegistry:
    return ShufflerRegistry({
        'test': shuffler
    })


@pytest.fixture
def in_memory_db():
    engine = create_engine("sqlite:///:memory:")
    metadata.create_all(engine)
    return engine


@pytest.fixture(scope="session", autouse=True)
def configure_mappers():
    start_mappers()


@pytest.fixture
def sqlalchemy_session(in_memory_db: Engine, configure_mappers: None):
    SessionFactory = sessionmaker(bind=in_memory_db)
    session = SessionFactory()

    yield session

    session.close()
    in_memory_db.dispose()