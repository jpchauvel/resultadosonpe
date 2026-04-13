# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false, reportExplicitAny=false, reportAttributeAccessIssue=false, reportArgumentType=false

import pathlib
import sys
from unittest.mock import MagicMock

import pytest
import urllib3
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import ONPEAPIError, ONPEClient

scenarios("error_handling.feature")


def _mock_response(status: int, data: bytes = b"") -> MagicMock:
    response = MagicMock()
    response.status = status
    response.data = data
    return response


@pytest.fixture
def context() -> dict[str, object]:
    return {
        "client": None,
        "result": None,
        "error": None,
        "handled": False,
    }


@given("the ONPE API returns HTTP status 204 for an election")
def given_http_204(context: dict[str, object]) -> None:
    http = MagicMock()
    http.request.return_value = _mock_response(204)
    context["client"] = ONPEClient(http=http)


@given("the ONPE API returns HTTP status 500 for an election")
def given_http_500(context: dict[str, object]) -> None:
    http = MagicMock()
    response_data = b'{"message": "Server error"}'
    http.request.return_value = _mock_response(500, response_data)
    context["client"] = ONPEClient(http=http)


@given("the ONPE API connection times out")
def given_connection_timeout(
    context: dict[str, object],
) -> None:
    http = MagicMock()
    http.request.side_effect = urllib3.exceptions.MaxRetryError(
        pool=None,
        url=(
            "https://resultadoelectoral.onpe.gob.pe/"
            "presentacion-backend/"
            "resumen-general/participantes"
            "?idEleccion=10&tipoFiltro=eleccion"
        ),
        reason=urllib3.exceptions.TimeoutError("timed out"),
    )
    context["client"] = ONPEClient(http=http)


@when("the response is processed by the API client")
def when_response_processed(
    context: dict[str, object],
) -> None:
    client = context["client"]
    assert isinstance(client, ONPEClient)
    try:
        context["result"] = client.get_candidates(10)
        context["handled"] = True
    except ONPEAPIError as exc:
        context["error"] = exc
        context["handled"] = True


@when("the API client attempts to fetch data")
def when_client_fetches_data(
    context: dict[str, object],
) -> None:
    client = context["client"]
    assert isinstance(client, ONPEClient)
    try:
        context["result"] = client.get_candidates(10)
        context["handled"] = True
    except ONPEAPIError as exc:
        context["error"] = exc
        context["handled"] = True


@then("an empty list should be returned")
def then_empty_list_returned(
    context: dict[str, object],
) -> None:
    assert context["result"] == []


@then("no exception should be raised")
def then_no_exception_raised(
    context: dict[str, object],
) -> None:
    assert context["error"] is None


@then("the client should handle the error gracefully")
def then_error_handled_gracefully(
    context: dict[str, object],
) -> None:
    assert context["handled"] is True
    assert isinstance(context["error"], ONPEAPIError)


@then("no unhandled exception should propagate")
def then_no_unhandled_exception(
    context: dict[str, object],
) -> None:
    assert context["handled"] is True


@then("the client should handle the timeout gracefully")
def then_timeout_handled_gracefully(
    context: dict[str, object],
) -> None:
    assert context["handled"] is True
    assert isinstance(context["error"], ONPEAPIError)
    assert context["error"].status_code is None
