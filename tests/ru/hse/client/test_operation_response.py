import pytest

from ru.hse.OperationResponse import OperationResponse


def test_response_string():
    assert (
        str(OperationResponse(OperationResponse.SUCCEED, "detail")) == "SUCCEED[detail]"
    )


@pytest.mark.parametrize(
    ("wire", "code", "body"),
    [("0", 0, None), ("0|1|a|b", 0, "a|b")],
)
def test_parse_response(wire, code, body):
    response = OperationResponse.from_string(wire)
    assert response.code == code
    assert response.body == body
    assert response.to_result_string() == wire


def test_nested_response():
    wire = "4|3|0|1|detail"
    response = OperationResponse.from_string(wire)
    assert response.code == OperationResponse.INCORRECT_RESPONSE
    assert isinstance(response.body, OperationResponse)
    assert response.body.code == OperationResponse.SUCCEED
    assert response.body.body == "detail"
    assert response.to_result_string() == wire
    assert str(response) == "INCORRECT RESPONCE[SUCCEED[detail]]"


@pytest.mark.parametrize("wire", ["not-a-response", "0|2|invalid"])
def test_invalid_response(wire):
    assert OperationResponse.from_string(wire).code == OperationResponse.UNDEFINED_ERROR
