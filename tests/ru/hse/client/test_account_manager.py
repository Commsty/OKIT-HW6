from unittest.mock import create_autospec, patch

import pytest

from ru.hse.Account import Account
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager


@pytest.fixture
def manager():
    return AccountManager(
        create_autospec(IAuthorizationSource), create_autospec(IAccountDataSource)
    )


@pytest.mark.parametrize("operation", ["register", "login"])
def test_auth_error(manager, operation):
    unexpected = OperationResponse(999)
    with patch.object(manager, f"call_{operation}", return_value=unexpected):
        assert getattr(manager, operation)("user", "test-value") is None
    error = manager.get_exceptions()[0]
    assert isinstance(error, OperationException)
    assert error.response.code == OperationResponse.INCORRECT_RESPONSE
    assert error.response.body is unexpected


def test_logout_error(manager):
    account = Account("user")
    account.active_session = 7
    manager.active_accounts["user"] = account
    unexpected = OperationResponse(999)
    with patch.object(manager, "call_logout", return_value=unexpected):
        assert manager.logout(account) is False
    error = manager.get_exceptions()[0]
    assert isinstance(error, OperationException)
    assert error.response.code == OperationResponse.INCORRECT_RESPONSE
    assert error.response.body is unexpected


def test_register_zero_session(manager):
    manager.server_auth_data.register.return_value = OperationResponse(
        OperationResponse.SUCCEED, 0
    )
    account = manager.register("user", "test-value")
    assert isinstance(account, Account)
    assert account.active_session == 0
    assert account.storage is manager.server_accounts_data
    manager.server_auth_data.register.assert_called_once_with(
        "user", "encoded_test-value"
    )


def test_register_bool_session(manager):
    response = OperationResponse(OperationResponse.SUCCEED, True)
    manager.server_auth_data.register.return_value = response
    result = manager.call_register("user", "test-value")
    assert result.code == OperationResponse.INCORRECT_RESPONSE
    assert result.body is response


def test_logout_zero_session(manager):
    account = Account("user")
    account.active_session = 0
    manager.active_accounts["user"] = account
    manager.server_auth_data.logout.return_value = OperationResponse(
        OperationResponse.SUCCEED
    )
    assert manager.logout(account) is True
    manager.server_auth_data.logout.assert_called_once_with("user", 0)
    assert "user" not in manager.active_accounts


def test_missing_auth(manager):
    manager.server_auth_data = None
    response = manager.call_register("user", "test-value")
    assert response.code == OperationResponse.CONNECTION_ERROR
