from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import create_engine
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.orm import sessionmaker

from apps.types import SessionGetAllResponse, SessionGetResponse, SessionPatchRequest, SessionPatchResponse, SessionPostRequest, SessionPostResponse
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

sessionMapper = persistence.SessionMapper(
    registry=registry
)


def get_database_session() -> Generator[SQLAlchemySession, None, None]:
    with get_session() as db_session:
        yield db_session


@app.get(
    path="/session",
    status_code=status.HTTP_200_OK,
    response_model=SessionGetAllResponse,
)
def retrieve_all_sessions_endpoint(
    expand: str | None = Query(default=None, alias="$expand"), 
    db_session: SQLAlchemySession = Depends(get_database_session)
):
    repository = repositories.SqlAlchemySessionRepository(
        mapper=sessionMapper,
        session=db_session
    )

    sessions = services.retrieve_all_sessions(
        repository=repository
    )

    return SessionGetAllResponse(
        sessions=[
            SessionGetResponse(
                session_id=session.session_id,
                owner_id=session.owner.user_id,
                participants=[p.user_id for p in session.participants],
                state=session.state,
                algorithm=session.matcher.identifier if session.matcher is not None else None,
            )
            for session in sessions
        ]
    ) 


@app.get(
    path="/session/{session_id}",
    status_code=status.HTTP_200_OK,
    response_model=SessionGetResponse,
)
def retrieve_session_endpoint(
    session_id: str,
    expand: str | None = Query(default=None, alias="$expand"),
    db_session: SQLAlchemySession = Depends(get_database_session)
):
    repository = repositories.SqlAlchemySessionRepository(
        mapper=sessionMapper,
        session=db_session
    )

    try:
        session = services.retrieve_session(
            session_id=session_id,
            repository=repository
        )
    except (services.InvalidSession) as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    return SessionGetResponse(
        session_id=session.session_id,
        owner_id=session.owner.user_id,
        participants=[p.user_id for p in session.participants],
        state=session.state,
        algorithm=session.matcher.identifier if session.matcher is not None else None,
    )


@app.post(
    path="/session/{session_id}",
    status_code=status.HTTP_201_CREATED,
    response_model=SessionPostResponse,
)
def create_session_endpoint(
    session_id: str,
    request: SessionPostRequest,
    db_session: SQLAlchemySession = Depends(get_database_session),
):
    user = model.User(
        user_id=request.user_id,
        username=request.username
    )

    repository = repositories.SqlAlchemySessionRepository(
        mapper=sessionMapper,
        session=db_session
    )

    try:
        session = services.create_session(
            session_id=session_id,
            owner=user,
            repo=repository,
            databaseSession=db_session
        )
    except (model.InvalidSessionStateTransition, services.InvalidSession) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e) 
        )

    return SessionPostResponse(
        session_id=session.session_id,
        owner_id=session.owner.user_id,
        participants=[p.user_id for p in session.participants],
        state=session.state,
        algorithm=session.matcher.identifier if session.matcher is not None else None,
    )


@app.patch(
    path="/session/{session_id}",
    status_code=status.HTTP_200_OK,
    response_model=SessionPatchResponse,
)
def update_session_endpoint(
    session_id: str,
    request: SessionPatchRequest,
    db_session: SQLAlchemySession = Depends(get_database_session),
):
    user = model.User(
        user_id=request.user_id,
        username=request.username
    )

    repository = repositories.SqlAlchemySessionRepository(
        mapper=sessionMapper,
        session=db_session
    )

    try:
        session = services.update_session(
            session_id=session_id,
            user=user,
            shuffler_registry=registry,
            payload=request,
            database_session=db_session,
            repository=repository
        )
    except (services.Unauthorized) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e) 
        )
    except (services.InvalidSession, model.CannotModifyParticipants, model.InvalidSessionStateTransition, model.InvalidShufflerFunction) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e) 
        )

    return SessionPatchResponse(
        session_id=session.session_id,
        owner_id=session.owner.user_id,
        participants=[p.user_id for p in session.participants],
        state=session.state,
        algorithm=session.matcher.identifier if session.matcher is not None else None,
    )