from pathlib import Path
from subprocess import TimeoutExpired
from unittest.mock import patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize(
    ("method", "arguments", "endpoint", "data"),
    [
        (
            "withdraw",
            {"login": "user", "session": 7, "balance": 2.5},
            "/account/withdraw",
            {"login": "user", "session": 7, "amount": 2.5},
        ),
        (
            "deposit",
            {"login": "user", "session": 7, "balance": 2.5},
            "/account/deposit",
            {"login": "user", "session": 7, "amount": 2.5},
        ),
        (
            "get_balance",
            {"login": "user", "session": 7},
            "/account/balance",
            {"login": "user", "session": 7},
        ),
        (
            "register",
            {"login": "user", "password": "test-value"},
            "/register",
            {"login": "user", "password": "test-value"},
        ),
        (
            "login",
            {"login": "user", "password": "test-value"},
            "/login",
            {"login": "user", "password": "test-value"},
        ),
        (
            "logout",
            {"login": "user", "active_session": 7},
            "/account/logout",
            {"login": "user", "session": 7},
        ),
    ],
)
def test_http_request(method, arguments, endpoint, data):
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"
        result = getattr(client, method)(**arguments)

    assert result.code == OperationResponse.SUCCEED
    post.assert_called_once()
    assert post.call_args.args == (f"https://example.test{endpoint}",)
    assert post.call_args.kwargs["json"] == data
    assert post.call_args.kwargs["timeout"] > 0
    assert post.call_args.kwargs.get("verify", True) is True
    post.return_value.raise_for_status.assert_called_once_with()


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (requests.ConnectionError("offline"), OperationResponse.CONNECTION_ERROR),
        (requests.Timeout("timeout"), OperationResponse.UNDEFINED_ERROR),
    ],
)
def test_http_error(error, code):
    with patch("ru.hse.client.ApiClient.requests.post", side_effect=error):
        response = ApiClient("https://example.test").withdraw("user", 7, 2.5)
    assert response.code == code
    assert response.body == str(error)


def test_ping_command():
    host = "localhost"
    with patch(
        "ru.hse.client.ApiClient.shutil.which", return_value="/sbin/ping"
    ), patch("ru.hse.client.ApiClient.subprocess.run") as run:
        run.return_value.returncode = 0
        assert ApiClient("https://example.test").ping(host, 3) is True

    run.assert_called_once()
    assert run.call_args.args[0] == [str(Path("/sbin/ping").resolve()), "-c", "3", host]
    assert run.call_args.kwargs.get("shell", False) is False
    assert run.call_args.kwargs["timeout"] > 0


@pytest.mark.parametrize("host", ["-n", "localhost; echo unsafe"])
def test_ping_rejects_unsafe_host(host):
    with patch("ru.hse.client.ApiClient.subprocess.run") as run:
        assert ApiClient("https://example.test").ping(host, 1) is False
    run.assert_not_called()


def test_ping_rejects_zero_attempts():
    with patch("ru.hse.client.ApiClient.subprocess.run") as run:
        assert ApiClient("https://example.test").ping("localhost", 0) is False
    run.assert_not_called()


def test_ping_timeout():
    with patch(
        "ru.hse.client.ApiClient.shutil.which", return_value="/sbin/ping"
    ), patch(
        "ru.hse.client.ApiClient.subprocess.run", side_effect=TimeoutExpired("ping", 5)
    ):
        assert ApiClient("https://example.test").ping("localhost", 1) is False
