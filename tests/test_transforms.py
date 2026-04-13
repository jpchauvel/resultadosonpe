import json
import pathlib
import sys
from collections.abc import Mapping
from datetime import datetime
from typing import cast

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Candidate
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


def _build_candidates(
    name: str,
) -> list[Candidate]:
    payload = _load_fixture(name)
    items = cast(list[Mapping[str, object]], payload["data"])
    return [Candidate.from_dict(item) for item in items]


class TestTopN:
    def test_returns_empty_when_input_empty(
        self,
    ) -> None:
        assert top_n([], n=10) == []

    def test_returns_exactly_n_items(self) -> None:
        pres_fixture = "onpe-api-participantes-presidencial.json"
        candidates = _build_candidates(pres_fixture)

        result = top_n(candidates, n=10)

        assert len(result) == 10

    def test_returns_all_when_fewer_than_n(
        self,
    ) -> None:
        candidates = _build_candidates(
            "onpe-api-participantes-presidencial.json"
        )[:5]

        result = top_n(candidates, n=10)

        assert len(result) == 5

    def test_sorts_descending_by_total_valid_votes(
        self,
    ) -> None:
        candidates = _build_candidates(
            "onpe-api-participantes-presidencial.json"
        )

        result = top_n(candidates, n=10)

        def votes(c: Candidate) -> int:
            return c.total_valid_votes

        assert result == sorted(
            result,
            key=votes,
            reverse=True,
        )
        max_votes = max(votes(c) for c in candidates)
        assert result[0].total_valid_votes == max_votes


class TestTruncateName:
    def test_truncates_long_name(self) -> None:
        long_name = (
            "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"
        )
        name = long_name

        result = truncate_name(name, max_len=25)

        assert len(result) == 25
        assert result.endswith("\u2026")

    def test_does_not_truncate_exact_max_len(
        self,
    ) -> None:
        name = "A" * 25

        result = truncate_name(name, max_len=25)

        assert result == name

    def test_does_not_truncate_short_name(
        self,
    ) -> None:
        name = "FUERZA POPULAR"

        result = truncate_name(name, max_len=25)

        assert result == "FUERZA POPULAR"


class TestExtractDisplayName:
    def test_extracts_shorter_name_for_candidate(
        self,
    ) -> None:
        candidates = _build_candidates(
            "onpe-api-participantes-presidencial.json"
        )
        candidate = next(c for c in candidates if c.candidate_name is not None)

        result = extract_display_name(candidate)

        assert result
        assert len(result) < len(candidate.candidate_name or "")

    def test_uses_last_two_words_for_long_name(
        self,
    ) -> None:
        candidate = Candidate(
            party_name="X",
            party_code=1,
            total_valid_votes=100,
            valid_votes_pct=10.0,
            votes_cast_pct=8.0,
            candidate_name=("RAFAEL BERNARDO L\u00d3PEZ ALIAGA CAZORLA"),
        )

        result = extract_display_name(candidate)

        assert result == "ALIAGA CAZORLA"

    def test_uses_last_word_for_two_word_name(
        self,
    ) -> None:
        candidate = Candidate(
            party_name="X",
            party_code=1,
            total_valid_votes=100,
            valid_votes_pct=10.0,
            votes_cast_pct=8.0,
            candidate_name="KEIKO FUJIMORI",
        )

        result = extract_display_name(candidate)

        assert result == "FUJIMORI"

    def test_returns_truncated_party_when_no_candidate(
        self,
    ) -> None:
        candidates = _build_candidates("onpe-api-participantes-senadores.json")
        party = candidates[0]

        result = extract_display_name(party)

        assert result == truncate_name(party.party_name)


class TestFormatting:
    def test_format_percentage(self) -> None:
        assert format_percentage(24.707) == "24.71%"

    def test_format_timestamp_dd_mm_yyyy_hh_mm(
        self,
    ) -> None:
        dt = datetime(2026, 4, 12, 19, 0)

        assert format_timestamp(dt) == "12/04/2026 19:00"


class TestPrepareChartData:
    def test_returns_labels_values_and_pcts(self) -> None:
        candidates = _build_candidates(
            "onpe-api-participantes-presidencial.json"
        )

        labels, values, pcts = prepare_chart_data(candidates, n=10)

        assert len(labels) == 10
        assert len(values) == 10
        assert len(pcts) == 10
        assert values == sorted(values, reverse=True)
        assert all(isinstance(label, str) for label in labels)
        assert all(isinstance(value, int) for value in values)
        assert all(isinstance(p, float) for p in pcts)

    def test_handles_empty_input(self) -> None:
        labels, values, pcts = prepare_chart_data([], n=10)

        assert labels == []
        assert values == []
        assert pcts == []

    def test_pcts_match_candidate_valid_votes_pct(
        self,
    ) -> None:
        candidates = _build_candidates(
            "onpe-api-participantes-presidencial.json"
        )

        _, _, pcts = prepare_chart_data(candidates, n=10)

        top_candidates = sorted(
            candidates,
            key=lambda c: c.total_valid_votes,
            reverse=True,
        )[:10]
        expected = [c.valid_votes_pct for c in top_candidates]
        assert pcts == expected
