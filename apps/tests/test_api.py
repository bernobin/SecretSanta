import uuid

import requests

from apps.types import SessionParticipantsPutRequest, SessionPostRequest
from services.config import get_api_url


def test_happy_path_returns_201_and_created_session_id():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=1,
        username="user",
    )

    r = requests.put(
        f"{get_api_url()}/sessions/{session_id}",
        json=data.model_dump()
    )

    assert r.status_code == 201
    assert r.json()["session_id"] == session_id


def test_unhappy_path_returns_400_and_error_message():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=1,
        username="user",
    )

    url = f"{get_api_url()}/sessions/{session_id}"

    requests.put(url, json=data.model_dump())
    
    data = SessionPostRequest(
        user_id=2,
        username="user",
    )
    r = requests.put(url, json=data.model_dump())

    assert r.status_code == 400
    assert r.json()["detail"] == f"A session with id: {session_id} already exists"



def test_happy_path_add_participant():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=1,
        username="user",
    )

    url = f"{get_api_url()}/sessions/{session_id}"

    requests.put(url, json=data.model_dump())

    data = SessionParticipantsPutRequest(
        username="user2",
    )
    
    url = f"{get_api_url()}/sessions/{session_id}/participants/{2}"

    r = requests.put(url, json=data.model_dump())

    assert r.status_code == 201
    assert r.json()["user_id"] == 2
    assert r.json()["username"] == "user2"
