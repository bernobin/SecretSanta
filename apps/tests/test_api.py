import pytest
import requests

from apps.types import SessionPostRequest
from services.config import get_api_url


@pytest.mark.usefixtures("restart_api")
def test_happy_path_returns_201_and_created_session_id():
    session_id = 'test'
    data: SessionPostRequest = {
        'user_id': 1,
        'username': 'user',
        'session_id': session_id
    }
    
    url = get_api_url()

    r = requests.post(f"{url}/session", json=data)

    assert r.status_code == 201
    assert r.json()["session_id"] == session_id


@pytest.mark.usefixtures("restart_api")
def test_unhappy_path_returns_400_and_error_message():
    session_id = 'test'
    data: SessionPostRequest = {
        'user_id': 1,
        'username': 'user',
        'session_id': session_id
    }
    
    url = get_api_url()

    requests.post(f"{url}/session", json=data)
    r = requests.post(f"{url}/session", json=data)

    assert r.status_code == 400
    assert r.json()["message"] == f"Invalid Session with id: ${session_id}"
