# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false, reportExplicitAny=false, reportUnknownParameterType=false

import pathlib
import sys
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Participante
from resultadosonpe.transforms import (
    extract_display_name,
    format_percentage,
    top_n,
    truncate_name,
)


scenarios("data_transforms.feature")


def _participante(
    party: str,
    votes: int,
    candidate: str | None = None,
) -> Participante:
    return Participante(
        nombre_agrupacion_politica=party,
        codigo_agrupacion_politica=1,
        total_votos_validos=votes,
        porcentaje_votos_validos=0.0,
        porcentaje_votos_emitidos=0.0,
        nombre_candidato=candidate,
        dni_candidato=None,
    )


@pytest.fixture
def context() -> dict[str, Any]:
    return {
        "participantes": [],
        "name": None,
        "max_len": None,
        "candidate_name": None,
        "percentage": None,
        "result": None,
    }


@given("presidential results with 36 candidates")
def given_36_candidates(context: dict[str, Any]) -> None:
    context["participantes"] = [
        _participante(f"PARTY {index}", index, f"CANDIDATE {index}")
        for index in range(1, 37)
    ]


@given("election results with only 5 participants")
def given_5_participants(context: dict[str, Any]) -> None:
    context["participantes"] = [
        _participante(f"PARTY {index}", index, f"CANDIDATE {index}")
        for index in range(1, 6)
    ]


@given('a party named "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"')
def given_long_party_name(context: dict[str, Any]) -> None:
    context["name"] = "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"


@given('a party named "FUERZA POPULAR"')
def given_short_party_name(context: dict[str, Any]) -> None:
    context["name"] = "FUERZA POPULAR"


@given('a presidential candidate named "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"')
def given_presidential_candidate_name(context: dict[str, Any]) -> None:
    context["candidate_name"] = "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"


@given("a vote percentage value of 24.707")
def given_vote_percentage(context: dict[str, Any]) -> None:
    context["percentage"] = 24.707


@when("top 10 are selected by valid votes")
def when_top_10_selected(context: dict[str, Any]) -> None:
    context["result"] = top_n(context["participantes"], n=10)


@when("the name is formatted for display with max 25 characters")
def when_name_formatted_with_max_25(context: dict[str, Any]) -> None:
    context["max_len"] = 25
    context["result"] = truncate_name(context["name"], max_len=context["max_len"])


@when("the display name is extracted")
def when_display_name_extracted(context: dict[str, Any]) -> None:
    participante = _participante(
        party="RENOVACIÓN POPULAR",
        votes=695,
        candidate=context["candidate_name"],
    )
    context["result"] = extract_display_name(participante)


@when("formatted as a display percentage")
def when_formatted_as_display_percentage(context: dict[str, Any]) -> None:
    context["result"] = format_percentage(context["percentage"])


@then("exactly 10 candidates should be returned")
def then_10_candidates_returned(context: dict[str, Any]) -> None:
    assert len(context["result"]) == 10


@then("they should be sorted in descending vote order")
def then_sorted_descending(context: dict[str, Any]) -> None:
    votes = [participante.total_votos_validos for participante in context["result"]]
    assert votes == sorted(votes, reverse=True)


@then("the first candidate should have the most votes")
def then_first_has_most_votes(context: dict[str, Any]) -> None:
    assert context["result"][0].total_votos_validos == max(
        participante.total_votos_validos for participante in context["participantes"]
    )


@then("exactly 5 participants should be returned")
def then_5_participants_returned(context: dict[str, Any]) -> None:
    assert len(context["result"]) == 5


@then("the result should be at most 25 characters long")
def then_result_at_most_25(context: dict[str, Any]) -> None:
    assert len(context["result"]) <= 25


@then('the result should end with "…"')
def then_result_ends_with_ellipsis(context: dict[str, Any]) -> None:
    assert context["result"].endswith("…")


@then('the result should equal "FUERZA POPULAR"')
def then_result_equals_fuerza_popular(context: dict[str, Any]) -> None:
    assert context["result"] == "FUERZA POPULAR"


@then("the result should not be empty")
def then_result_not_empty(context: dict[str, Any]) -> None:
    assert context["result"] != ""


@then("the result should be shorter than the full name")
def then_result_shorter_than_full_name(context: dict[str, Any]) -> None:
    assert len(context["result"]) < len(context["candidate_name"])


@then('the result should be "24.71%"')
def then_result_equals_24_71(context: dict[str, Any]) -> None:
    assert context["result"] == "24.71%"
