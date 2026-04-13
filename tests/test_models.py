import json
import pathlib
import sys
from datetime import datetime
from typing import Any

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import (
    Candidate,
    Election,
    ElectionResult,
    ElectoralProcess,
    Totals,
)

FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class TestElectoralProcess:
    def test_parse_from_fixture(self) -> None:
        payload = _load_fixture("onpe-api-proceso-activo.json")
        process = ElectoralProcess.from_dict(payload["data"])

        assert process.id == 2
        assert isinstance(process.name, str)
        assert process.main_election_id == 10
        assert process.electoral_process_type == "bicameralidad"

    def test_process_date_is_datetime(self) -> None:
        payload = _load_fixture("onpe-api-proceso-activo.json")
        process = ElectoralProcess.from_dict(payload["data"])

        assert isinstance(process.process_date, datetime)


class TestElection:
    def test_parse_list_from_fixture(self) -> None:
        payload = _load_fixture("onpe-api-elecciones.json")
        elections = [Election.from_dict(item) for item in payload["data"]]

        assert len(elections) > 0
        main = next(e for e in elections if e.election_id == 10)
        assert main.is_main is True

    def test_fields_present(self) -> None:
        payload = _load_fixture("onpe-api-elecciones.json")
        election = Election.from_dict(payload["data"][1])

        assert hasattr(election, "id")
        assert hasattr(election, "name")
        assert hasattr(election, "election_id")
        assert hasattr(election, "url")
        assert hasattr(election, "is_main")


class TestTotals:
    def test_parse_from_fixture(self) -> None:
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totals = Totals.from_dict(payload["data"])

        assert totals.total_records == 92766
        assert isinstance(totals.tallied_count, int)
        assert isinstance(totals.tallied_records_pct, float)

    def test_last_updated_is_datetime(self) -> None:
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totals = Totals.from_dict(payload["data"])

        assert isinstance(totals.last_updated, datetime)

    def test_total_votes_fields(self) -> None:
        payload = _load_fixture("onpe-api-totales-presidencial.json")
        totals = Totals.from_dict(payload["data"])

        assert isinstance(totals.total_votes_cast, int)
        assert isinstance(totals.total_valid_votes, int)


class TestCandidate:
    def test_parse_presidential_with_candidate_name(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        candidate = Candidate.from_dict(payload["data"][0])

        assert isinstance(candidate.candidate_name, str)
        assert hasattr(candidate, "total_valid_votes")
        assert hasattr(candidate, "valid_votes_pct")
        assert hasattr(candidate, "votes_cast_pct")

    def test_parse_congressional_no_candidate_name(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-participantes-senadores.json")
        candidate = Candidate.from_dict(payload["data"][0])

        assert candidate.candidate_name is None
        assert isinstance(candidate.party_name, str)

    def test_parse_all_presidential_candidates(
        self,
    ) -> None:
        payload = _load_fixture("onpe-api-participantes-presidencial.json")
        candidates = [Candidate.from_dict(item) for item in payload["data"]]

        assert len(candidates) == 36


class TestElectionResult:
    def test_composite_model(self) -> None:
        fixture_name = "onpe-api-totales-presidencial.json"
        totals_payload = _load_fixture(fixture_name)
        fixture_name_cand = "onpe-api-participantes-presidencial.json"
        candidates_payload = _load_fixture(fixture_name_cand)
        model = ElectionResult(
            election_id=10,
            totals=Totals.from_dict(totals_payload["data"]),
            candidates=[
                Candidate.from_dict(item)
                for item in candidates_payload["data"][:2]
            ],
        )

        assert model.election_id == 10
        assert model.totals is not None
        assert len(model.candidates) == 2


class TestEdgeCases:
    def test_empty_candidates_list(self) -> None:
        empty: dict[str, Any] = {
            "success": True,
            "data": [],
        }
        result = [Candidate.from_dict(d) for d in empty["data"]]

        assert result == []

    def test_missing_optional_candidate_name(
        self,
    ) -> None:
        raw: dict[str, Any] = {
            "nombreAgrupacionPolitica": "FUERZA POPULAR",
            "codigoAgrupacionPolitica": 8,
            "totalVotosValidos": 327,
            "porcentajeVotosValidos": 11.625,
            "porcentajeVotosEmitidos": 9.802,
        }
        candidate = Candidate.from_dict(raw)

        assert candidate.candidate_name is None

    def test_timestamp_conversion(self) -> None:
        ts_ms = 1776038405499
        converted = datetime.fromtimestamp(ts_ms / 1000)

        assert isinstance(converted, datetime)
        assert converted.year >= 2020
