# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

import json
import pathlib
import sys
from datetime import datetime
from typing import Any

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import (
    Eleccion,
    Participante,
    ProcesoElectoral,
    ResultadoEleccion,
    Totales,
)


FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class TestProcesoElectoral:
    def test_parse_from_fixture(self):
        payload = _load_fixture("onpe-api-proceso-activo.json")
        proceso = ProcesoElectoral.from_dict(payload["data"])

        assert proceso.id == 2
        assert isinstance(proceso.nombre, str)
        assert proceso.id_eleccion_principal == 10
        assert proceso.tipo_proceso_electoral == "bicameralidad"

    def test_fecha_proceso_is_datetime(self):
        payload = _load_fixture("onpe-api-proceso-activo.json")
        proceso = ProcesoElectoral.from_dict(payload["data"])

        assert isinstance(proceso.fecha_proceso, datetime)


class TestEleccion:
    def test_parse_list_from_fixture(self):
        payload = _load_fixture("onpe-api-elecciones.json")
        elecciones = [Eleccion.from_dict(item) for item in payload["data"]]

        assert len(elecciones) > 0
        principal = next(e for e in elecciones if e.id_eleccion == 10)
        assert principal.es_principal is True

    def test_fields_present(self):
        payload = _load_fixture("onpe-api-elecciones.json")
        eleccion = Eleccion.from_dict(payload["data"][1])

        assert hasattr(eleccion, "id")
        assert hasattr(eleccion, "nombre")
        assert hasattr(eleccion, "id_eleccion")
        assert hasattr(eleccion, "url")
        assert hasattr(eleccion, "es_principal")


class TestTotales:
    def test_parse_from_fixture(self):
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totales = Totales.from_dict(payload["data"])

        assert totales.total_actas == 92766
        assert isinstance(totales.contabilizadas, int)
        assert isinstance(totales.actas_contabilizadas, float)

    def test_fecha_actualizacion_is_datetime(self):
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totales = Totales.from_dict(payload["data"])

        assert isinstance(totales.fecha_actualizacion, datetime)

    def test_total_votos_fields(self):
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totales = Totales.from_dict(payload["data"])

        assert isinstance(totales.total_votos_emitidos, int)
        assert isinstance(totales.total_votos_validos, int)


class TestParticipante:
    def test_parse_presidential_with_candidate_name(self):
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        participante = Participante.from_dict(payload["data"][0])

        assert isinstance(participante.nombre_candidato, str)
        assert hasattr(participante, "total_votos_validos")
        assert hasattr(participante, "porcentaje_votos_validos")
        assert hasattr(participante, "porcentaje_votos_emitidos")

    def test_parse_congressional_no_candidate_name(self):
        payload = _load_fixture("onpe-api-participantes-senadores.json")
        participante = Participante.from_dict(payload["data"][0])

        assert participante.nombre_candidato is None
        assert isinstance(participante.nombre_agrupacion_politica, str)

    def test_parse_all_presidential_candidates(self):
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        participantes = [Participante.from_dict(item) for item in payload["data"]]

        assert len(participantes) == 36


class TestResultadoEleccion:
    def test_composite_model(self):
        totales_payload = _load_fixture("onpe-api-totales-presidencial.json")
        participantes_payload = _load_fixture(
            "onpe-api-participantes-presidencial.json"
        )
        model = ResultadoEleccion(
            election_id=10,
            totales=Totales.from_dict(totales_payload["data"]),
            participantes=[
                Participante.from_dict(item)
                for item in participantes_payload["data"][:2]
            ],
        )

        assert model.election_id == 10
        assert model.totales is not None
        assert len(model.participantes) == 2


class TestEdgeCases:
    def test_empty_participantes_list(self):
        empty = {"success": True, "data": []}
        result = [Participante.from_dict(d) for d in empty["data"]]

        assert result == []

    def test_missing_optional_candidate_name(self):
        raw = {
            "nombreAgrupacionPolitica": "FUERZA POPULAR",
            "codigoAgrupacionPolitica": 8,
            "totalVotosValidos": 327,
            "porcentajeVotosValidos": 11.625,
            "porcentajeVotosEmitidos": 9.802,
        }
        participante = Participante.from_dict(raw)

        assert participante.nombre_candidato is None

    def test_timestamp_conversion(self):
        ts_ms = 1776038405499
        converted = datetime.fromtimestamp(ts_ms / 1000)

        assert isinstance(converted, datetime)
        assert converted.year >= 2020
