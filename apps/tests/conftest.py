import time

import pytest
import requests
from requests.exceptions import ConnectionError

from services.config import get_api_url


def wait_for_webapp_to_come_up():
    deadline = time.time() + 10
    url = f"{get_api_url()}/docs"

    while time.time() < deadline:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return
        except ConnectionError:
            pass

        time.sleep(0.5)

    pytest.fail("API never came up")


@pytest.fixture(scope="session", autouse=True)
def api_is_running():
    wait_for_webapp_to_come_up()