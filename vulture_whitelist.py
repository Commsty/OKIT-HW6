from vulture.whitelists.whitelist_utils import Whitelist

_ = Whitelist()

# Public methods and response constants remain part of the existing API.
_.ping
_.get_account_manager
_.ACCOUNT_MANAGER_RESPONSE
_.NO_USER_INCORRECT_PASSWORD_RESPONSE
_.UNDEFINED_ERROR_RESPONSE
_.INCORRECT_SESSION_RESPONSE
_.SUCCEED_RESPONSE
_.NO_MONEY_RESPONSE
_.ENCODING_ERROR_RESPONSE
_.ALREADY_INITIATED_RESPONSE
_.NULL_ARGUMENT_EXCEPTION

# Pytest invokes the fixture; mocks supply these attributes dynamically.
_.setup_client
_.side_effect
_.text
_.returncode
