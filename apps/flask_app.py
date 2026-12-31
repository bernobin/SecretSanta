from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain_model import model
from infrastructure import orm, repositories
from services import config
from services.create_session import create_session

orm.start_mappers()
get_session = sessionmaker(bind=create_engine(config.get_postgres_uri()))
app = Flask(__name__)

@app.route("/session", methods=['POST'])
def create_session_endpoint():
    db_session = get_session()

    user = model.User(
        user_id=request.json['user_id'],
        username=request.json['username']
    )

    repository = repositories.FakeSessionRepository()
    db_session = repositories.FakeSession()

    session_id = create_session(
        session_id=request.json['session_id'],
        owner=user,
        repo=repository,
        databaseSession=db_session
    )

    return jsonify({'session_id': session_id}), 201