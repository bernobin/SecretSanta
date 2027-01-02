import uuid

import requests

from apps.types import SessionPatchRequest, SessionPostRequest
from services.config import get_api_url


def test_happy_path_returns_201_and_created_session_id():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=1,
        username="user",
    )

    r = requests.post(
        f"{get_api_url()}/session/{session_id}",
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

    url = f"{get_api_url()}/session/{session_id}"

    requests.post(url, json=data.model_dump())
    r = requests.post(url, json=data.model_dump())

    assert r.status_code == 400
    assert r.json()["detail"] == f"Invalid Session with id: {session_id}"



def test_happy_path_update_participants():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=1,
        username="user",
    )

    url = f"{get_api_url()}/session/{session_id}"

    requests.post(url, json=data.model_dump())

    data = SessionPatchRequest(
        user_id=2,
        username="user2",
    )
    
    url = f"{get_api_url()}/session/{session_id}"

    r = requests.patch(url, json=data.model_dump())

    assert r.status_code == 200
    assert 1 in r.json()["participants"]
    assert 2 in r.json()["participants"]


