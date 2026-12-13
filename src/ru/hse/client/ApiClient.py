import ipaddress
from pathlib import Path
import re
import shutil

# Required for the local ping executable.
import subprocess  # nosec B404

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def _post(
        self, endpoint: str, data: dict[str, str | int | float]
    ) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{endpoint}",
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except Exception as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw",
            {"login": login, "session": session, "amount": balance},
        )

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/deposit",
            {"login": login, "session": session, "amount": balance},
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    @staticmethod
    def _valid_host(host: str) -> bool:
        try:
            ipaddress.ip_address(host)
        except ValueError:
            return len(host) <= 253 and all(
                re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
                for label in host.removesuffix(".").split(".")
            )
        return True

    def ping(self, host: str, retry_count: int) -> bool:
        if retry_count <= 0 or not self._valid_host(host):
            return False
        executable = shutil.which("ping")
        if executable is None:
            return False
        try:
            # Absolute executable and validated host, without a shell.
            result = subprocess.run(  # nosec B603
                [str(Path(executable).resolve()), "-c", str(retry_count), host],
                check=False,
                timeout=5 * retry_count,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False
