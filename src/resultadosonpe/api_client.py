# pyright: reportAny=false, reportExplicitAny=false
from __future__ import annotations

import json
from typing import Any, Final, cast

import urllib3
from urllib3.util import Retry

from .models import Eleccion, Participante, ProcesoElectoral, Totales


class ONPEAPIError(Exception):
    status_code: int | None

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class ONPEClient:
    BASE_URL: Final[str] = (
        "https://resultadoelectoral.onpe.gob.pe/presentacion-backend/"
    )
    DEFAULT_HEADERS: Final[dict[str, str]] = {
        "Accept": "application/json",
        "Referer": "https://resultadoelectoral.onpe.gob.pe/",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    }
    http: urllib3.PoolManager

    def __init__(self, http: urllib3.PoolManager | None = None) -> None:
        self.http = http or urllib3.PoolManager(
            retries=Retry(
                total=3,
                backoff_factor=0.5,
                status_forcelist=[500, 502, 503, 504],
            )
        )

    def get_proceso_activo(self) -> ProcesoElectoral:
        payload = self._get_json("proceso-electoral/activo")
        if payload is None:
            raise ONPEAPIError("Unexpected empty response", status_code=204)
        return ProcesoElectoral.from_dict(cast(dict[str, Any], payload["data"]))

    def get_elecciones(self, id_proceso: int) -> list[Eleccion]:
        payload = self._get_json(f"eleccion/proceso/{id_proceso}")
        if payload is None:
            raise ONPEAPIError("Unexpected empty response", status_code=204)
        data = cast(list[dict[str, Any]], payload["data"])
        return [Eleccion.from_dict(item) for item in data]

    def get_participantes(self, id_eleccion: int) -> list[Participante]:
        payload = self._get_json(
            f"participante/eleccion/{id_eleccion}",
            allow_no_content=True,
        )
        if payload is None:
            return []
        data = cast(list[dict[str, Any]], payload["data"])
        return [Participante.from_dict(item) for item in data]

    def get_totales(self, id_eleccion: int) -> Totales | None:
        payload = self._get_json(
            f"participante/totales/eleccion/{id_eleccion}",
            allow_no_content=True,
        )
        if payload is None:
            return None
        return Totales.from_dict(cast(dict[str, Any], payload["data"]))

    def _get_json(
        self, path: str, allow_no_content: bool = False
    ) -> dict[str, Any] | None:
        url = f"{self.BASE_URL}{path}"
        try:
            response = self.http.request("GET", url, headers=self.DEFAULT_HEADERS)
        except urllib3.exceptions.HTTPError as exc:
            raise ONPEAPIError(f"Request failed: {exc}", status_code=None) from exc

        if response.status == 204 and allow_no_content:
            return None

        if response.status >= 400:
            message = self._extract_message(response.data) or "HTTP request failed"
            raise ONPEAPIError(message, status_code=response.status)

        try:
            payload = cast(dict[str, Any], json.loads(response.data.decode("utf-8")))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ONPEAPIError(
                "Invalid JSON response", status_code=response.status
            ) from exc

        if not payload.get("success", False):
            message = (
                payload.get("message") or "ONPE API reported unsuccessful response"
            )
            raise ONPEAPIError(message, status_code=response.status)

        return payload

    @staticmethod
    def _extract_message(raw_data: bytes) -> str | None:
        if not raw_data:
            return None
        try:
            parsed = json.loads(raw_data.decode("utf-8"))
        except UnicodeDecodeError, json.JSONDecodeError:
            return None
        message = parsed.get("message")
        return str(message) if message else None
