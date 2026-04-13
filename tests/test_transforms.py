# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnknownParameterType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

import json
import pathlib
import sys
from collections.abc import Mapping
from datetime import datetime
from typing import cast

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Participante
from resultadosonpe.transforms import (
    extract_display_name,
    format_percentage,
    format_timestamp,
    prepare_chart_data,
    top_n,
    truncate_name,
)


FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, object]:
    return cast(
        dict[str, object],
        json.loads((FIXTURES / name).read_text(encoding="utf-8")),
    )


def _build_participantes(name: str) -> list[Participante]:
    payload = _load_fixture(name)
    items = cast(list[Mapping[str, object]], payload["data"])
    participantes = [Participante.from_dict(item) for item in items]
    return participantes


class TestTopN:
    def test_returns_empty_when_input_empty(self):
        assert top_n([], n=10) == []

    def test_returns_exactly_n_items_when_available(self):
        participantes = _build_participantes("onpe-api-participantes-presidencial.json")

        result = top_n(participantes, n=10)

        assert len(result) == 10

    def test_returns_all_when_fewer_than_n(self):
        participantes = _build_participantes(
            "onpe-api-participantes-presidencial.json"
        )[:5]

        result = top_n(participantes, n=10)

        assert len(result) == 5

    def test_sorts_descending_by_total_votos_validos(self):
        participantes = _build_participantes("onpe-api-participantes-presidencial.json")

        result = top_n(participantes, n=10)

        def votos(participante: Participante) -> int:
            return participante.total_votos_validos

        assert result == sorted(
            result,
            key=votos,
            reverse=True,
        )
        assert result[0].total_votos_validos == max(votos(p) for p in participantes)


class TestTruncateName:
    def test_truncates_when_name_is_longer_than_max_len(self):
        name = "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"

        result = truncate_name(name, max_len=25)

        assert len(result) == 25
        assert result.endswith("…")

    def test_does_not_truncate_when_name_exactly_max_len(self):
        name = "A" * 25

        result = truncate_name(name, max_len=25)

        assert result == name

    def test_does_not_truncate_when_name_shorter_than_max_len(self):
        name = "FUERZA POPULAR"

        result = truncate_name(name, max_len=25)

        assert result == "FUERZA POPULAR"


class TestExtractDisplayName:
    def test_extracts_shorter_name_for_presidential_candidate(self):
        participantes = _build_participantes("onpe-api-participantes-presidencial.json")
        candidato = next(p for p in participantes if p.nombre_candidato is not None)

        result = extract_display_name(candidato)

        assert result
        assert len(result) < len(candidato.nombre_candidato or "")

    def test_uses_last_two_words_for_long_candidate_name(self):
        participante = Participante(
            nombre_agrupacion_politica="X",
            codigo_agrupacion_politica=1,
            total_votos_validos=100,
            porcentaje_votos_validos=10.0,
            porcentaje_votos_emitidos=8.0,
            nombre_candidato="RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA",
        )

        result = extract_display_name(participante)

        assert result == "ALIAGA CAZORLA"

    def test_uses_last_word_for_two_word_candidate_name(self):
        participante = Participante(
            nombre_agrupacion_politica="X",
            codigo_agrupacion_politica=1,
            total_votos_validos=100,
            porcentaje_votos_validos=10.0,
            porcentaje_votos_emitidos=8.0,
            nombre_candidato="KEIKO FUJIMORI",
        )

        result = extract_display_name(participante)

        assert result == "FUJIMORI"

    def test_returns_truncated_party_name_when_no_candidate(self):
        participantes = _build_participantes("onpe-api-participantes-senadores.json")
        partido = participantes[0]

        result = extract_display_name(partido)

        assert result == truncate_name(partido.nombre_agrupacion_politica)


class TestFormatting:
    def test_format_percentage_to_two_decimals_with_suffix(self):
        assert format_percentage(24.707) == "24.71%"

    def test_format_timestamp_dd_mm_yyyy_hh_mm(self):
        dt = datetime(2026, 4, 12, 19, 0)

        assert format_timestamp(dt) == "12/04/2026 19:00"


class TestPrepareChartData:
    def test_prepare_chart_data_returns_labels_and_values(self):
        participantes = _build_participantes("onpe-api-participantes-presidencial.json")

        labels, values = prepare_chart_data(participantes, n=10)

        assert len(labels) == 10
        assert len(values) == 10
        assert values == sorted(values, reverse=True)
        assert all(isinstance(label, str) for label in labels)
        assert all(isinstance(value, int) for value in values)

    def test_prepare_chart_data_handles_empty_input(self):
        labels, values = prepare_chart_data([], n=10)

        assert labels == []
        assert values == []
