# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false, reportExplicitAny=false

import json
import pathlib
import sys
from datetime import datetime
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Participante, ProcesoElectoral, Totales


scenarios("api_parsing.feature")

FIXTURES = pathlib.Path("tests/fixtures")


def _load_fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def context() -> dict[str, Any]:
    return {"raw": None, "parsed": None, "error": None}


@given("the ONPE API returns presidential participantes data")
def given_presidential_participantes(context: dict[str, Any]) -> None:
    context["raw"] = _load_fixture("onpe-api-participantes-presidencial.json")


@given("the ONPE API returns senadores participantes data")
def given_senadores_participantes(context: dict[str, Any]) -> None:
    context["raw"] = _load_fixture("onpe-api-participantes-senadores.json")


@given("the ONPE API returns totals for presidential election")
def given_presidential_totals(context: dict[str, Any]) -> None:
    context["raw"] = _load_fixture("onpe-api-totales-presidencial.json")


@given("the ONPE API returns the active electoral process")
def given_proceso_activo(context: dict[str, Any]) -> None:
    context["raw"] = _load_fixture("onpe-api-proceso-activo.json")


@given("the ONPE API returns an empty data list for participantes")
def given_empty_participantes(context: dict[str, Any]) -> None:
    context["raw"] = {"success": True, "data": []}


@when("the response is parsed into Participante models")
def when_parse_participantes(context: dict[str, Any]) -> None:
    try:
        context["parsed"] = [
            Participante.from_dict(item) for item in context["raw"]["data"]
        ]
    except Exception as exc:  # pragma: no cover - kept for BDD state capture
        context["error"] = exc


@when("the totals are parsed into a Totales model")
def when_parse_totales(context: dict[str, Any]) -> None:
    context["parsed"] = Totales.from_dict(context["raw"]["data"])


@when("the proceso is parsed into a ProcesoElectoral model")
def when_parse_proceso(context: dict[str, Any]) -> None:
    context["parsed"] = ProcesoElectoral.from_dict(context["raw"]["data"])


@when("the response is parsed")
def when_parse_raw_response(context: dict[str, Any]) -> None:
    try:
        context["parsed"] = [
            Participante.from_dict(item) for item in context["raw"]["data"]
        ]
    except Exception as exc:  # pragma: no cover - kept for BDD state capture
        context["error"] = exc


@then("there should be 36 candidates")
def then_should_have_36_candidates(context: dict[str, Any]) -> None:
    assert len(context["parsed"]) == 36


@then("each candidate should have a party name")
def then_each_candidate_has_party_name(context: dict[str, Any]) -> None:
    assert all(
        participante.nombre_agrupacion_politica for participante in context["parsed"]
    )


@then("each candidate should have a candidate name")
def then_each_candidate_has_candidate_name(context: dict[str, Any]) -> None:
    assert all(participante.nombre_candidato for participante in context["parsed"])


@then("all vote counts should be non-negative numbers")
def then_votes_non_negative(context: dict[str, Any]) -> None:
    assert all(
        participante.total_votos_validos >= 0 for participante in context["parsed"]
    )


@then("there should be 35 parties")
def then_should_have_35_parties(context: dict[str, Any]) -> None:
    assert len(context["parsed"]) == 35


@then("each party should have a name")
def then_each_party_has_name(context: dict[str, Any]) -> None:
    assert all(
        participante.nombre_agrupacion_politica for participante in context["parsed"]
    )


@then("no party should have a candidate name")
def then_no_party_has_candidate_name(context: dict[str, Any]) -> None:
    assert all(
        participante.nombre_candidato is None for participante in context["parsed"]
    )


@then("the total actas count should be greater than zero")
def then_total_actas_greater_than_zero(context: dict[str, Any]) -> None:
    assert context["parsed"].total_actas > 0


@then("the update timestamp should be a valid datetime")
def then_timestamp_is_datetime(context: dict[str, Any]) -> None:
    assert isinstance(context["parsed"].fecha_actualizacion, datetime)


@then("the process id should be 2")
def then_process_id_is_2(context: dict[str, Any]) -> None:
    assert context["parsed"].id == 2


@then("the principal election id should be 10")
def then_principal_election_id_is_10(context: dict[str, Any]) -> None:
    assert context["parsed"].id_eleccion_principal == 10


@then("the result should be an empty list")
def then_result_empty_list(context: dict[str, Any]) -> None:
    assert context["parsed"] == []


@then("no error should be raised")
def then_no_error(context: dict[str, Any]) -> None:
    assert context["error"] is None
