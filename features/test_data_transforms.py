# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false, reportExplicitAny=false, reportUnknownParameterType=false

import pathlib
import sys
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Candidate
from resultadosonpe.transforms import (
    extract_display_name,
    format_percentage,
    prepare_chart_data,
    top_n,
    truncate_name,
)

scenarios("data_transforms.feature")


def _candidate(
    party: str,
    votes: int,
    candidate_name: str | None = None,
) -> Candidate:
    return Candidate(
        party_name=party,
        party_code=1,
        total_valid_votes=votes,
        valid_votes_pct=0.0,
        votes_cast_pct=0.0,
        candidate_name=candidate_name,
        candidate_dni=None,
    )


@pytest.fixture
def context() -> dict[str, Any]:
    return {
        "candidates": [],
        "name": None,
        "max_len": None,
        "candidate_name": None,
        "percentage": None,
        "result": None,
    }


@given("presidential results with 36 candidates")
def given_36_candidates(context: dict[str, Any]) -> None:
    context["candidates"] = [
        _candidate(f"PARTY {i}", i, f"CANDIDATE {i}") for i in range(1, 37)
    ]


@given("election results with only 5 candidates")
def given_5_candidates(context: dict[str, Any]) -> None:
    context["candidates"] = [
        _candidate(f"PARTY {i}", i, f"CANDIDATE {i}") for i in range(1, 6)
    ]


LONG_PARTY_NAME = "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"


@given(f'a party named "{LONG_PARTY_NAME}"')
def given_long_party_name(context: dict[str, Any]) -> None:
    context["name"] = LONG_PARTY_NAME


@given('a party named "FUERZA POPULAR"')
def given_short_party_name(context: dict[str, Any]) -> None:
    context["name"] = "FUERZA POPULAR"


@given('a presidential candidate named "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"')
def given_presidential_candidate_name(
    context: dict[str, Any],
) -> None:
    context["candidate_name"] = "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"


@given("a vote percentage value of 24.707")
def given_vote_percentage(context: dict[str, Any]) -> None:
    context["percentage"] = 24.707


@when("top 10 are selected by valid votes")
def when_top_10_selected(context: dict[str, Any]) -> None:
    context["result"] = top_n(context["candidates"], n=10)


@when("the name is formatted for display with max 25 characters")
def when_name_formatted_with_max_25(
    context: dict[str, Any],
) -> None:
    context["max_len"] = 25
    context["result"] = truncate_name(
        context["name"], max_len=context["max_len"]
    )


@when("the display name is extracted")
def when_display_name_extracted(context: dict[str, Any]) -> None:
    candidate = _candidate(
        party="RENOVACIÓN POPULAR",
        votes=695,
        candidate_name=context["candidate_name"],
    )
    context["result"] = extract_display_name(candidate)


@when("formatted as a display percentage")
def when_formatted_as_display_percentage(
    context: dict[str, Any],
) -> None:
    context["result"] = format_percentage(context["percentage"])


@then("exactly 10 candidates should be returned")
def then_10_candidates_returned(context: dict[str, Any]) -> None:
    assert len(context["result"]) == 10


@then("they should be sorted in descending vote order")
def then_sorted_descending(context: dict[str, Any]) -> None:
    votes = [c.total_valid_votes for c in context["result"]]
    assert votes == sorted(votes, reverse=True)


@then("the first candidate should have the most votes")
def then_first_has_most_votes(context: dict[str, Any]) -> None:
    assert context["result"][0].total_valid_votes == max(
        c.total_valid_votes for c in context["candidates"]
    )


@then("exactly 5 candidates should be returned")
def then_5_candidates_returned(context: dict[str, Any]) -> None:
    assert len(context["result"]) == 5


@then("the result should be at most 25 characters long")
def then_result_at_most_25(context: dict[str, Any]) -> None:
    assert len(context["result"]) <= 25


@then('the result should end with "…"')
def then_result_ends_with_ellipsis(
    context: dict[str, Any],
) -> None:
    assert context["result"].endswith("…")


@then('the result should equal "FUERZA POPULAR"')
def then_result_equals_fuerza_popular(
    context: dict[str, Any],
) -> None:
    assert context["result"] == "FUERZA POPULAR"


@then("the result should not be empty")
def then_result_not_empty(context: dict[str, Any]) -> None:
    assert context["result"] != ""


@then("the result should be shorter than the full name")
def then_result_shorter_than_full_name(
    context: dict[str, Any],
) -> None:
    assert len(context["result"]) < len(context["candidate_name"])


@then('the result should be "24.71%"')
def then_result_equals_24_71(context: dict[str, Any]) -> None:
    assert context["result"] == "24.71%"


@when("chart data is prepared for 10 candidates")
def when_chart_data_prepared(context: dict[str, Any]) -> None:
    labels, values, pcts = prepare_chart_data(context["candidates"], n=10)
    context["labels"] = labels
    context["values"] = values
    context["pcts"] = pcts


@then("the chart data should contain 10 labels")
def then_10_labels(context: dict[str, Any]) -> None:
    assert len(context["labels"]) == 10


@then("the chart data should contain 10 values")
def then_10_values(context: dict[str, Any]) -> None:
    assert len(context["values"]) == 10


@then("the chart data should contain 10 percentages")
def then_10_percentages(context: dict[str, Any]) -> None:
    assert len(context["pcts"]) == 10
    assert all(isinstance(p, float) for p in context["pcts"])
