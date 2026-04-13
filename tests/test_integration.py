# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnknownParameterType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

from __future__ import annotations

import json
import pathlib
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import ONPEAPIError
from resultadosonpe.app import ElectionApp
from resultadosonpe.models import Candidate, Totals
from resultadosonpe.transforms import prepare_chart_data
from resultadosonpe.widgets import ElectionChart, NavigableChart


def test_full_pipeline_presidential() -> None:
    fixture_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    with open(fixture_path, encoding="utf-8") as f:
        data = json.load(f)
    candidates = [Candidate.from_dict(d) for d in data["data"]]
    names, values, pcts = prepare_chart_data(candidates, n=10)
    assert len(names) == 10
    assert len(values) == 10
    assert len(pcts) == 10
    assert all(isinstance(v, int | float) for v in values)
    assert values[0] >= values[-1]


def test_full_pipeline_all_elections() -> None:
    test_cases = [
        ("tests/fixtures/onpe-api-participantes-senadores.json", "senators"),
        (
            "tests/fixtures/onpe-api-participantes-parlamento.json",
            "parliament",
        ),
    ]
    for fixture, election_name in test_cases:
        fixture_path = pathlib.Path(fixture)
        with open(fixture_path, encoding="utf-8") as f:
            data = json.load(f)
        candidates = [Candidate.from_dict(d) for d in data["data"]]
        names, values, _pcts = prepare_chart_data(candidates, n=10)
        assert len(names) <= 10, f"{election_name}: too many names"
        assert len(names) == len(values), f"{election_name}: mismatch"


@pytest.mark.asyncio
async def test_app_mounts_with_mocked_client() -> None:
    mock_client = MagicMock()
    mock_client.get_candidates.side_effect = ONPEAPIError(
        "API unavailable", status_code=503
    )

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(delay=0.5)
            assert app.is_running


@pytest.mark.asyncio
async def test_refresh_cycle_with_mocked_data() -> None:
    pres_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    tot_path = pathlib.Path(
        "tests/fixtures/onpe-api-totales-presidencial.json"
    )
    sen_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-senadores.json"
    )
    parl_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-parlamento.json"
    )

    with open(pres_path, encoding="utf-8") as f:
        pres_data = json.load(f)
    with open(tot_path, encoding="utf-8") as f:
        tot_data = json.load(f)
    with open(sen_path, encoding="utf-8") as f:
        sen_data = json.load(f)
    with open(parl_path, encoding="utf-8") as f:
        parl_data = json.load(f)

    pres_candidates = [Candidate.from_dict(d) for d in pres_data["data"]]
    sen_candidates = [Candidate.from_dict(d) for d in sen_data["data"]]
    parl_candidates = [Candidate.from_dict(d) for d in parl_data["data"]]
    totals = Totals.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totals.return_value = totals
    mock_client.get_candidates.side_effect = lambda eid: {
        10: pres_candidates,
        15: sen_candidates,
        12: parl_candidates,
    }.get(eid, [])

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(delay=1.0)
            await pilot.press("r")
            await pilot.pause(delay=1.0)
            assert app.is_running


@pytest.mark.asyncio
async def test_navigable_charts_mount_with_mocked_data() -> None:
    mock_client = MagicMock()
    mock_client.get_candidates.side_effect = ONPEAPIError(
        "API unavailable", status_code=503
    )

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(delay=0.5)
            navigable_charts = app.query(NavigableChart)
            assert len(navigable_charts) == 3
            for nav_chart in navigable_charts:
                assert len(nav_chart.query(ElectionChart)) == 1


@pytest.mark.asyncio
async def test_chart_receives_all_candidates() -> None:
    pres_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    tot_path = pathlib.Path(
        "tests/fixtures/onpe-api-totales-presidencial.json"
    )

    with open(pres_path, encoding="utf-8") as f:
        pres_data = json.load(f)
    with open(tot_path, encoding="utf-8") as f:
        tot_data = json.load(f)

    pres_candidates = [Candidate.from_dict(d) for d in pres_data["data"]]
    totals = Totals.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totals.return_value = totals

    def get_candidates(election_id: int) -> list[Candidate]:
        if election_id == 10:
            return pres_candidates
        return []

    mock_client.get_candidates.side_effect = get_candidates

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            worker = app.action_refresh()
            await worker.wait()
            await pilot.pause(delay=0.5)
            chart = app.query_one("#chart-presidential", ElectionChart)
            assert len(chart._all_names) == len(pres_candidates)


@pytest.mark.asyncio
async def test_navigation_buttons_work_in_app() -> None:
    pres_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    tot_path = pathlib.Path(
        "tests/fixtures/onpe-api-totales-presidencial.json"
    )

    with open(pres_path, encoding="utf-8") as f:
        pres_data = json.load(f)
    with open(tot_path, encoding="utf-8") as f:
        tot_data = json.load(f)

    pres_candidates = [Candidate.from_dict(d) for d in pres_data["data"]]
    totals = Totals.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totals.return_value = totals

    def get_candidates(election_id: int) -> list[Candidate]:
        if election_id == 10:
            return pres_candidates
        return []

    mock_client.get_candidates.side_effect = get_candidates

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            worker = app.action_refresh()
            await worker.wait()
            await pilot.pause(delay=0.5)
            chart = app.query_one("#chart-presidential", ElectionChart)
            ws = chart._window_size

            _ = await pilot.click("#nav-right-chart-presidential")
            assert chart._offset == ws

            _ = await pilot.click("#nav-left-chart-presidential")
            assert chart._offset == 0


@pytest.mark.asyncio
async def test_navigation_does_not_trigger_refresh() -> None:
    pres_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    tot_path = pathlib.Path(
        "tests/fixtures/onpe-api-totales-presidencial.json"
    )

    with open(pres_path, encoding="utf-8") as f:
        pres_data = json.load(f)
    with open(tot_path, encoding="utf-8") as f:
        tot_data = json.load(f)

    pres_candidates = [Candidate.from_dict(d) for d in pres_data["data"]]
    totals = Totals.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totals.return_value = totals

    def get_candidates(election_id: int) -> list[Candidate]:
        if election_id == 10:
            return pres_candidates
        return []

    mock_client.get_candidates.side_effect = get_candidates

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            worker = app.action_refresh()
            await worker.wait()
            await pilot.pause(delay=0.5)

            initial_count = mock_client.get_candidates.call_count
            _ = await pilot.click("#nav-right-chart-presidential")
            await pilot.pause(delay=0.5)

            assert mock_client.get_candidates.call_count == initial_count


@pytest.mark.asyncio
async def test_chart_renders_leading_candidate_at_top() -> None:
    pres_path = pathlib.Path(
        "tests/fixtures/onpe-api-participantes-presidencial.json"
    )
    tot_path = pathlib.Path(
        "tests/fixtures/onpe-api-totales-presidencial.json"
    )

    with open(pres_path, encoding="utf-8") as f:
        pres_data = json.load(f)
    with open(tot_path, encoding="utf-8") as f:
        tot_data = json.load(f)

    pres_candidates = [Candidate.from_dict(d) for d in pres_data["data"]]
    totals = Totals.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totals.return_value = totals

    def get_candidates(election_id: int) -> list[Candidate]:
        if election_id == 10:
            return pres_candidates
        return []

    mock_client.get_candidates.side_effect = get_candidates

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            worker = app.action_refresh()
            await worker.wait()
            await pilot.pause(delay=0.5)
            chart = app.query_one("#chart-presidential", ElectionChart)

            with patch.object(chart.plt, "bar", wraps=chart.plt.bar) as spy:
                chart._render_window()
                await pilot.pause()

                spy.assert_called_once()
                rendered_names = list(spy.call_args[0][0])
                rendered_values = list(spy.call_args[0][1])

                expected_names = chart._all_names[: chart._window_size]
                expected_values = chart._all_values[: chart._window_size]

                assert rendered_names == expected_names[::-1]
                assert rendered_values == expected_values[::-1]
