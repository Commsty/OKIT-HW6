import os
import time
import socket
from shutil import which
import pytest
import requests
from subprocess import Popen, PIPE, TimeoutExpired
from pathlib import Path
from uuid import uuid4

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, process, timeout_s: float = 10.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Server exited with code {process.returncode}")
        try:
            response = requests.get(f"http://{host}:{port}/", timeout=0.3)
            if response.status_code == 200 and response.text.startswith(
                "Server is online."
            ):
                return
        except requests.RequestException:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


def _stop_server(process):
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.communicate(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.communicate(timeout=3)


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"
        java = which("java")
        if java is None:
            raise RuntimeError("Java is required for server tests")
        with socket.socket() as connection:
            connection.bind(("127.0.0.1", 0))
            port = connection.getsockname()[1]

        process = Popen(
            [java, "-jar", str(jar_path), str(port)],
            cwd=tmp_path_factory.mktemp("server"),
            stdin=PIPE,
            text=True,
        )

        try:
            _wait_port("127.0.0.1", port, process, timeout_s=12)
            yield f"http://127.0.0.1:{port}"
        finally:
            _stop_server(process)

    @pytest.fixture(autouse=True)
    def setup_client(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        # arrange
        login = f"register_{uuid4().hex}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        login = f"login_{uuid4().hex}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
