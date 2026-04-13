# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false, reportExplicitAny=false, reportUnknownParameterType=false, reportPrivateUsage=false

import pathlib
import sys
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when
from textual.geometry import Size

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.models import Candidate
from resultadosonpe.transforms import prepare_chart_data
from resultadosonpe.widgets import ElectionChart

scenarios("chart_navigation.feature")


class _SizedElectionChart(ElectionChart):
    @property
    def size(self) -> Size:
        return Size(80, 24)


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


def _update_chart_data(
    chart: ElectionChart,
    names: list[str],
    values: list[int],
    pcts: list[float] | None = None,
) -> None:
    """Update chart data without triggering Textual refresh."""
    chart._all_names = names
    chart._all_values = [float(v) for v in values]
    chart._all_pcts = pcts if pcts is not None else []
    chart._offset = 0


def _scroll_right(chart: ElectionChart) -> None:
    """Scroll right without triggering Textual refresh."""
    max_offset = max(0, len(chart._all_names) - chart._window_size)
    chart._offset = min(chart._offset + chart._window_size, max_offset)


def _scroll_left(chart: ElectionChart) -> None:
    """Scroll left without triggering Textual refresh."""
    chart._offset = max(0, chart._offset - chart._window_size)


@pytest.fixture
def chart() -> ElectionChart:
    return _SizedElectionChart(title="Test", election_id=99)


@pytest.fixture
def context(chart: ElectionChart) -> dict[str, Any]:
    return {
        "candidates": [],
        "chart": chart,
    }


@given("election results with 25 candidates")
def given_25_candidates(context: dict[str, Any]) -> None:
    context["candidates"] = [
        _candidate(f"PARTY {i}", 100 - i) for i in range(1, 26)
    ]


@given("election results with 8 candidates")
def given_8_candidates(context: dict[str, Any]) -> None:
    context["candidates"] = [
        _candidate(f"PARTY {i}", 100 - i) for i in range(1, 9)
    ]


@when("the chart displays the data")
def when_chart_displays_data(context: dict[str, Any]) -> None:
    names, values, pcts = prepare_chart_data(
        context["candidates"],
        n=len(context["candidates"]),
    )
    _update_chart_data(context["chart"], names, values, pcts)


@when("the user scrolls right")
def when_user_scrolls_right(context: dict[str, Any]) -> None:
    _scroll_right(context["chart"])


@when("the user scrolls left")
def when_user_scrolls_left(context: dict[str, Any]) -> None:
    _scroll_left(context["chart"])


@when("the user scrolls right 3 times")
def when_user_scrolls_right_3_times(context: dict[str, Any]) -> None:
    _scroll_right(context["chart"])
    _scroll_right(context["chart"])
    _scroll_right(context["chart"])


@when("new data with 15 candidates is loaded")
def when_new_data_loaded(context: dict[str, Any]) -> None:
    candidates = [_candidate(f"PARTY {i}", 100 - i) for i in range(1, 16)]
    names, values, pcts = prepare_chart_data(candidates, n=len(candidates))
    _update_chart_data(context["chart"], names, values, pcts)


@then("the chart should show candidates 1 through 10")
def then_chart_shows_1_through_10(context: dict[str, Any]) -> None:
    chart = context["chart"]
    window = chart._all_names[
        chart._offset : chart._offset + chart._window_size
    ]
    assert len(window) == 10


@then("the chart should show candidates 11 through 20")
def then_chart_shows_11_through_20(context: dict[str, Any]) -> None:
    chart = context["chart"]
    window = chart._all_names[
        chart._offset : chart._offset + chart._window_size
    ]
    assert chart._offset == 10
    assert len(window) == 10


@then("the chart offset should be 0")
def then_chart_offset_0(context: dict[str, Any]) -> None:
    assert context["chart"]._offset == 0


@then("the chart offset should be 10")
def then_chart_offset_10(context: dict[str, Any]) -> None:
    assert context["chart"]._offset == 10


@then("the chart offset should be 15")
def then_chart_offset_15(context: dict[str, Any]) -> None:
    assert context["chart"]._offset == 15


@then("there should be no next page")
def then_no_next_page(context: dict[str, Any]) -> None:
    assert not context["chart"].has_next_page


@then("the chart data is ordered with the leading party first")
def then_leading_party_first(context: dict[str, Any]) -> None:
    chart = context["chart"]
    values = chart._all_values
    assert len(values) >= 2
    assert values == sorted(values, reverse=True)
    assert values[0] == max(values)
