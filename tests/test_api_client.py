# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

import json
import pathlib
import sys
from unittest.mock import MagicMock, patch

import pytest
import urllib3
from urllib3.util import Retry

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import ONPEAPIError, ONPEClient
from resultadosonpe.models import Eleccion, Participante, ProcesoElectoral, Totales


FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, object]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _mock_response(status: int, payload: dict[str, object] | None = None) -> MagicMock:
    response = MagicMock()
    response.status = status
    response.data = json.dumps(payload).encode("utf-8") if payload is not None else b""
    return response


class TestONPEClient:
    def test_get_proceso_activo_parses_model_from_fixture(self):
        payload = _load_fixture("onpe-api-proceso-activo.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        proceso = client.get_proceso_activo()

        assert isinstance(proceso, ProcesoElectoral)
        assert proceso.id == 2
        assert proceso.id_eleccion_principal == 10

    def test_get_elecciones_parses_list_from_fixture(self):
        payload = _load_fixture("onpe-api-elecciones.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        elecciones = client.get_elecciones(2)

        assert len(elecciones) > 0
        assert all(isinstance(item, Eleccion) for item in elecciones)
        assert any(item.es_principal for item in elecciones)

    def test_get_participantes_parses_presidential_fixture(self):
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        participantes = client.get_participantes(10)

        assert len(participantes) == 36
        assert all(isinstance(item, Participante) for item in participantes)
        assert all(item.total_votos_validos >= 0 for item in participantes)
        assert all(item.nombre_candidato for item in participantes)

    def test_get_participantes_returns_empty_list_on_204(self):
        http = MagicMock()
        http.request.return_value = _mock_response(204)
        client = ONPEClient(http=http)

        participantes = client.get_participantes(14)

        assert participantes == []

    def test_get_totales_parses_model_from_fixture(self):
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        totales = client.get_totales(10)

        assert isinstance(totales, Totales)
        assert totales is not None
        assert totales.total_actas == 92766

    def test_get_totales_returns_none_on_204(self):
        http = MagicMock()
        http.request.return_value = _mock_response(204)
        client = ONPEClient(http=http)

        totales = client.get_totales(13)

        assert totales is None

    def test_http_500_raises_onpe_api_error(self):
        http = MagicMock()
        http.request.return_value = _mock_response(500, {"message": "Server error"})
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_proceso_activo()

        assert exc.value.status_code == 500

    def test_http_404_raises_onpe_api_error_with_status_and_message(self):
        http = MagicMock()
        http.request.return_value = _mock_response(404, {"message": "Not found"})
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_elecciones(999)

        assert exc.value.status_code == 404
        assert "Not found" in str(exc.value)

    def test_timeout_error_is_wrapped_as_onpe_api_error(self):
        http = MagicMock()
        http.request.side_effect = urllib3.exceptions.TimeoutError("timed out")
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_participantes(10)

        assert exc.value.status_code is None
        assert "timed out" in str(exc.value)

    def test_success_false_raises_onpe_api_error(self):
        http = MagicMock()
        http.request.return_value = _mock_response(
            200, {"success": False, "message": "Business error", "data": []}
        )
        client = ONPEClient(http=http)

        with pytest.raises(ONPEAPIError) as exc:
            client.get_participantes(10)

        assert "Business error" in str(exc.value)

    def test_request_sends_required_headers(self):
        payload = _load_fixture("onpe-api-proceso-activo.json")
        http = MagicMock()
        http.request.return_value = _mock_response(200, payload)
        client = ONPEClient(http=http)

        client.get_proceso_activo()

        _, kwargs = http.request.call_args
        headers = kwargs["headers"]
        assert headers["Accept"] == "application/json"
        assert headers["Referer"] == "https://resultadoelectoral.onpe.gob.pe/"
        assert headers["User-Agent"].startswith("Mozilla/5.0")

    def test_client_configures_retry_policy_on_pool_manager(self):
        with patch(
            "resultadosonpe.api_client.urllib3.PoolManager"
        ) as mock_pool_manager:
            ONPEClient()

        _, kwargs = mock_pool_manager.call_args
        retries = kwargs["retries"]
        assert isinstance(retries, Retry)
        assert retries.total == 3
        assert retries.backoff_factor == 0.5
        assert set(retries.status_forcelist) == {500, 502, 503, 504}
