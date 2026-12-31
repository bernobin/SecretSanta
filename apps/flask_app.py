from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain_model import model, shuffling
from infrastructure import orm, repositories, persistence
from services import config
from services import services


orm.start_mappers()

get_session = sessionmaker(bind=create_engine(config.get_postgres_uri()))

app = Flask(__name__)

registry = model.ShufflerRegistry({
    'random_cycle': shuffling.random_cycle
})

mapper = persistence.SessionMapper(
    registry=registry
)


@app.route("/session", methods=['POST'])
def create_session_endpoint():
    db_session = get_session()

    user = model.User(
        user_id=request.json['user_id'],
        username=request.json['username']
    )

    repository = repositories.SqlAlchemySessionRepository(
        mapper=mapper,
        session=db_session
    )

    try:
        session_id = services.create_session(
            session_id=request.json['session_id'],
            owner=user,
            repo=repository,
            databaseSession=db_session
        )
    except (model.InvalidSessionStateTransition, services.InvalidSession) as e:
        return jsonify({'message': str(e)})

    return jsonify({'session_id': session_id}), 201