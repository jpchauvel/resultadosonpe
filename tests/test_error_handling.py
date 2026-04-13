from __future__ import annotations

import pathlib
import sys
from datetime import datetime
from unittest.mock import patch

import pytest
from urllib3.util import Retry

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import (
    ONPEAPIError,
    ONPEClient,
)
from resultadosonpe.app import ElectionApp
from resultadosonpe.models import Candidate, Totals
from resultadosonpe.widgets import (
    ElectionChart,
    ProgressHeader,
)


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


def _fake_totals_zero_records() -> Totals:
    return Totals(
        tallied_records_pct=0.0,
        tallied_count=0,
        total_records=8000,
        voter_turnout=0.0,
        last_updated=datetime(2026, 4, 13, 8, 0),
        total_votes_cast=0,
        total_valid_votes=0,
    )


def test_api_client_has_retry_config() -> None:
    client = ONPEClient()
    retries = client.http.connection_pool_kw.get("retries")
    assert retries is not None
    assert isinstance(retries, Retry)
    assert retries.total == 3
    assert retries.backoff_factor == 1
    assert 500 in retries.status_forcelist  # type: ignore[operator]


@pytest.mark.asyncio
async def test_app_handles_all_api_errors() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        error = ONPEAPIError("Server Error", 500)
        mock_client.get_candidates.side_effect = error

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Connecting to ONPE" in content


@pytest.mark.asyncio
async def test_stale_indicator_after_failed_refresh() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value

        mock_client.get_candidates.return_value = _fake_candidates()
        mock_client.get_totals.return_value = _fake_totals()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Presidential" in content

            mock_client.get_candidates.side_effect = ONPEAPIError(
                "Connection lost", None
            )

            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            content = str(progress.content)
            assert "Stale data" in content


@pytest.mark.asyncio
async def test_rapid_refresh_no_crash() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_candidates.return_value = _fake_candidates()
        mock_client.get_totals.return_value = _fake_totals()

        async with ElectionApp().run_test() as pilot:
            for _ in range(5):
                await pilot.press("r")

            await pilot.pause()

            charts = pilot.app.query(ElectionChart)
            assert len(charts) == 3


@pytest.mark.asyncio
async def test_counting_not_started_on_zero_records() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_candidates.return_value = _fake_candidates()
        mock_client.get_totals.return_value = _fake_totals_zero_records()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Counting not started" in content


@pytest.mark.asyncio
async def test_empty_candidates_shows_no_data() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_candidates.return_value = []
        mock_client.get_totals.return_value = None

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            chart = pilot.app.query_one("#chart-presidential", ElectionChart)
            title = chart.plt.monitor.title
            assert "No nationwide data" in title
