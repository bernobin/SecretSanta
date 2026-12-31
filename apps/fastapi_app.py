from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.orm import sessionmaker

from apps.types import SessionPostRequest, SessionPostResponse
from domain_model import model, shuffling
from infrastructure import orm, persistence, repositories
from services import config, services


orm.start_mappers()

engine = create_engine(config.get_postgres_uri())
get_session = sessionmaker(bind=engine)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    orm.initialize_database(engine)

    yield

    engine.dispose()


app = FastAPI(lifespan=lifespan)

registry = model.ShufflerRegistry({
    "random_cycle": shuffling.random_cycle
})

mapper = persistence.SessionMapper(
    registry=registry
)


def get_database_session() -> Generator[SQLAlchemySession, None, None]:
    with get_session() as db_session:
        yield db_session


@app.post(
    "/session",
    status_code=201,
    response_model=SessionPostResponse,
    responses={
        400: {
            "description": "Invalid session state or session",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid session"}
                }
            }
        }
    }
)
def create_session_endpoint(
    request: SessionPostRequest,
    db_session: SQLAlchemySession = Depends(get_database_session),
):
    user = model.User(
        user_id=request.user_id,
        username=request.username
    )

    repository = repositories.SqlAlchemySessionRepository(
        mapper=mapper,
        session=db_session
    )

    try:
        session_id = services.create_session(
            session_id=request.session_id,
            owner=user,
            repo=repository,
            databaseSession=db_session
        )
    except (model.InvalidSessionStateTransition, services.InvalidSession) as e:
        raise HTTPException(
            status_code=400,
            detail=str(e) 
        )

    return {"session_id": session_id}
