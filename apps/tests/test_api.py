import uuid

import requests

from apps.types import SessionPostRequest
from services.config import get_api_url


def test_happy_path_returns_201_and_created_session_id():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=uuid.uuid4().int % (2**31 - 1) + 1,
        username="user",
        session_id=session_id
    )

    r = requests.post(
        f"{get_api_url()}/session",
        json=data.model_dump()
    )

    assert r.status_code == 201
    assert r.json()["session_id"] == session_id


def test_unhappy_path_returns_400_and_error_message():
    session_id = uuid.uuid4().hex
    data = SessionPostRequest(
        user_id=uuid.uuid4().int % (2**31 - 1) + 1,
        username="user",
        session_id=session_id
    )

    url = f"{get_api_url()}/session"

    requests.post(url, json=data.model_dump())
    r = requests.post(url, json=data.model_dump())

    assert r.status_code == 400
    assert r.json()["detail"] == f"Invalid Session with id: {session_id}"