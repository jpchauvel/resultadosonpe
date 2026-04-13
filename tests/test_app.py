from __future__ import annotations

import pathlib
import sys
from datetime import datetime
from unittest.mock import patch

import pytest

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.app import ElectionApp
from resultadosonpe.models import Candidate, Totals
from resultadosonpe.widgets import ElectionChart


def _fake_candidates() -> list[Candidate]:
    return [
        Candidate(
            party_name="PARTY A",
            party_code=1,
            candidate_name="ANA P\u00c9REZ",
            candidate_dni="00000001",
            total_valid_votes=1000,
            valid_votes_pct=50.0,
            votes_cast_pct=45.0,
        ),
        Candidate(
            party_name="PARTY B",
            party_code=2,
            candidate_name="LUIS TORRES",
            candidate_dni="00000002",
            total_valid_votes=800,
            valid_votes_pct=40.0,
            votes_cast_pct=36.0,
        ),
    ]


def _fake_totals() -> Totals:
    return Totals(
        tallied_records_pct=12.5,
        tallied_count=1000,
        total_records=8000,
        voter_turnout=70.0,
        last_updated=datetime(2026, 4, 13, 10, 30),
        total_votes_cast=20000,
        total_valid_votes=18000,
    )


def test_app_attributes_and_methods_present() -> None:
    app = ElectionApp()

    assert app.TITLE == "ONPE Election Results 2026"
    assert any(binding.key == "q" for binding in app.BINDINGS)
    assert any(binding.key == "r" for binding in app.BINDINGS)
    assert hasattr(app, "compose")
    assert hasattr(app, "on_mount")
    assert hasattr(app, "action_refresh")
    assert hasattr(app, "action_quit")


@pytest.mark.asyncio
async def test_app_mounts_with_three_charts() -> None:
    async with ElectionApp().run_test() as pilot:
        charts = pilot.app.query(ElectionChart)
        assert len(charts) == 3
        pres_chart = pilot.app.query_one(
            "#chart-presidential",
            ElectionChart,
        )
        assert pres_chart is not None
        sen_chart = pilot.app.query_one(
            "#chart-senators",
            ElectionChart,
        )
        assert sen_chart is not None
        parl_chart = pilot.app.query_one(
            "#chart-parliament",
            ElectionChart,
        )
        assert parl_chart is not None


@pytest.mark.asyncio
async def test_action_refresh_updates() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_candidates.return_value = _fake_candidates()
        mock_client.get_totals.return_value = _fake_totals()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()
            assert (
                pilot.app.query_one(
                    "#chart-presidential",
                    ElectionChart,
                )
                is not None
            )
            assert (
                pilot.app.query_one("#chart-senators", ElectionChart)
                is not None
            )
            assert (
                pilot.app.query_one("#chart-parliament", ElectionChart)
                is not None
            )
