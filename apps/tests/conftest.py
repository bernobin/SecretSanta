from pathlib import Path
import time

import pytest
import requests
from requests.exceptions import ConnectionError

from services.config import get_api_url


def wait_for_webapp_to_come_up():
    deadline = time.time() + 10
    url = get_api_url()
    while time.time() < deadline:
        try:
            return requests.get(url)
        except ConnectionError:
            time.sleep(0.5)
    pytest.fail("API never came up")


@pytest.fixture
def restart_api():
    (Path(__file__).parent.parent / "flask_app.py").touch()
    time.sleep(0.5)
    wait_for_webapp_to_come_up()
