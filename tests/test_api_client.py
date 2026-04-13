import json
import pathlib
import sys
from unittest.mock import MagicMock, patch

import pytest
import urllib3
from urllib3.util import Retry

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import (
    ONPEAPIError,
    ONPEClient,
)
from resultadosonpe.models import (
    Candidate,
    Election,
    ElectoralProcess,
    Totals,
)

FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, object]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _mock_response(
    status: int,
    payload: dict[str, object] | None = None,
) -> MagicMock:
    response = MagicMock()
    response.status = status
    if payload is not None:
        response.data = json.dumps(payload).encode("utf-8")
    else:
        response.data = b""
    return response


class TestONPEClient:
    def test_get_active_process_parses_model(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-proceso-activo.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        process = client.get_active_process()

        assert isinstance(process, ElectoralProcess)
        assert process.id == 2
        assert process.main_election_id == 10

    def test_get_elections_parses_list(self) -> None:
        payload = _load_fixture("onpe-api-elecciones.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        elections = client.get_elections(2)

        assert len(elections) > 0
        assert all(isinstance(item, Election) for item in elections)
        assert any(item.is_main for item in elections)

    def test_get_candidates_parses_presidential(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        candidates = client.get_candidates(10)

        assert len(candidates) == 36
        assert all(isinstance(item, Candidate) for item in candidates)
        assert all(item.total_valid_votes >= 0 for item in candidates)
        assert all(item.candidate_name for item in candidates)

    def test_get_candidates_returns_empty_on_204(
        self,
    ) -> None:
        http = MagicMock()
        http.request.return_value = _mock_response(204)
        client = ONPEClient(http=http)

        candidates = client.get_candidates(14)

        assert candidates == []

    def test_get_totals_parses_model(self) -> None:
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        totals = client.get_totals(10)

        assert isinstance(totals, Totals)
        assert totals is not None
        assert totals.total_records == 92766

    def test_get_totals_returns_none_on_204(
        self,
    ) -> None:
        http = MagicMock()
        http.request.return_value = _mock_response(204)
        client = ONPEClient(http=http)

        totals = client.get_totals(13)

        assert totals is None

    def test_http_500_raises_onpe_api_error(
        self,
    ) -> None:
        http = MagicMock()
        error_response = {"message": "Server error"}
        http.request.return_value = _mock_response(500, error_response)
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_active_process()

        assert exc.value.status_code == 500

    def test_http_404_raises_with_status_and_message(
        self,
    ) -> None:
        http = MagicMock()
        error_response = {"message": "Not found"}
        http.request.return_value = _mock_response(404, error_response)
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_elections(999)

        assert exc.value.status_code == 404
        assert "Not found" in str(exc.value)

    def test_timeout_wrapped_as_onpe_api_error(
        self,
    ) -> None:
        http = MagicMock()
        http.request.side_effect = urllib3.exceptions.TimeoutError("timed out")
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_candidates(10)

        assert exc.value.status_code is None
        assert "timed out" in str(exc.value)

    def test_success_false_raises_onpe_api_error(
        self,
    ) -> None:
        http = MagicMock()
        http.request.return_value = _mock_response(
            200,
            {
                "success": False,
                "message": "Business error",
                "data": [],
            },
        )
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_candidates(10)

        assert "Business error" in str(exc.value)

    def test_request_sends_required_headers(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-proceso-activo.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        client.get_active_process()

        _, kwargs = http.request.call_args
        headers = kwargs["headers"]
        assert headers["Accept"] == "*/*"
        assert headers["Referer"] == "https://resultadoelectoral.onpe.gob.pe/"
        assert headers["User-Agent"].startswith("Mozilla/5.0")
        assert "sec-ch-ua" in headers
        assert headers["sec-ch-ua-mobile"] == "?0"

    def test_html_response_raises_onpe_api_error(
        self,
    ) -> None:
        http = MagicMock()
        response = MagicMock()
        response.status = 200
        response.data = b"<!doctype html><html></html>"
        response.headers = {"Content-Type": "text/html; charset=utf-8"}
        http.request.return_value = response
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError, match="CloudFront SPA"):
            client.get_active_process()

    def test_client_configures_retry_policy(
        self,
    ) -> None:
        with patch(
            "resultadosonpe.api_client.urllib3.PoolManager"
        ) as mock_pool_manager:
            ONPEClient()

        _, kwargs = mock_pool_manager.call_args
        retries = kwargs["retries"]
        assert isinstance(retries, Retry)
        assert retries.total == 3
        assert retries.backoff_factor == 1
        assert set(retries.status_forcelist) == {
            500,
            502,
            503,
            504,
        }
