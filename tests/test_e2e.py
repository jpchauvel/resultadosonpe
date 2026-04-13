"""E2E tests against the live ONPE API.

Marked with ``pytest.mark.e2e`` for selective execution::

    uv run pytest -m e2e          # run only E2E
    uv run pytest -m "not e2e"    # skip E2E

Between election periods the ONPE CloudFront distribution
serves the Angular SPA shell (``Content-Type: text/html``) for
every backend route.  When that happens the API client raises
``ONPEAPIError("Invalid JSON response")``.  Tests detect this
and call ``pytest.skip`` so the suite stays green.
"""

from __future__ import annotations

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import ONPEAPIError, ONPEClient
from resultadosonpe.models import (
    Candidate,
    Election,
    ElectoralProcess,
    Totals,
)
from resultadosonpe.transforms import prepare_chart_data

e2e = pytest.mark.e2e

_NO_DATA_MESSAGES = frozenset(
    {
        "Invalid JSON response",
        "Unexpected empty response",
        "HTML response from API (CloudFront SPA fallback)",
    }
)


def _is_no_active_election(exc: ONPEAPIError) -> bool:
    return str(exc) in _NO_DATA_MESSAGES


def _get_active_process_or_skip() -> ElectoralProcess:
    client = ONPEClient()
    try:
        return client.get_active_process()
    except ONPEAPIError as exc:
        if _is_no_active_election(exc):
            pytest.skip("ONPE API returning HTML — no active election")
        raise


@e2e
class TestLiveActiveProcess:
    def test_active_process_or_skip(self) -> None:
        process = _get_active_process_or_skip()

        assert isinstance(process, ElectoralProcess)
        assert process.id > 0
        assert isinstance(process.name, str)
        assert len(process.name) > 0
        assert process.main_election_id > 0
        assert process.process_date.year >= 2025


@e2e
class TestLiveElections:
    def test_elections_or_skip(self) -> None:
        process = _get_active_process_or_skip()
        client = ONPEClient()
        elections = client.get_elections(process.id)

        assert isinstance(elections, list)
        assert len(elections) > 0
        assert all(isinstance(el, Election) for el in elections)

        main = [el for el in elections if el.is_main]
        assert len(main) >= 1


@e2e
class TestLiveCandidates:
    def test_candidates_or_skip(self) -> None:
        _get_active_process_or_skip()
        client = ONPEClient()

        for eid in (10, 15, 12):
            candidates = client.get_candidates(eid)
            assert isinstance(candidates, list)
            if candidates:
                assert all(isinstance(c, Candidate) for c in candidates)
                assert all(c.party_name for c in candidates)


@e2e
class TestLiveTotals:
    def test_totals_or_skip(self) -> None:
        _get_active_process_or_skip()
        client = ONPEClient()
        totals = client.get_totals(10)

        if totals is not None:
            assert isinstance(totals, Totals)
            assert totals.total_records > 0
            assert totals.tallied_records_pct >= 0.0


@e2e
class TestLiveFullPipeline:
    def test_chart_pipeline_or_skip(self) -> None:
        _get_active_process_or_skip()
        client = ONPEClient()

        for eid in (10, 15, 12):
            candidates = client.get_candidates(eid)
            names, values, pcts = prepare_chart_data(candidates)
            assert len(names) == len(values)
            assert len(pcts) == len(names)
            if candidates:
                assert len(names) <= 10
                assert all(isinstance(n, str) for n in names)
                assert all(isinstance(v, int) for v in values)
                if len(values) > 1:
                    assert values[0] >= values[-1]


@e2e
class TestLiveChartNavigation:
    def test_paging_arithmetic_with_live_data(self) -> None:
        _ = _get_active_process_or_skip()
        client = ONPEClient()

        for eid in (10, 15, 12):
            candidates = client.get_candidates(eid)
            if not candidates:
                continue
            names, _, _pcts = prepare_chart_data(candidates, n=len(candidates))
            total = len(names)
            window_size = 10
            offset = 0
            pages_seen = 0
            while offset < total:
                end = min(offset + window_size, total)
                window = names[offset:end]
                assert len(window) > 0
                assert len(window) <= window_size
                pages_seen += 1
                offset += window_size
            expected_pages = (total + window_size - 1) // window_size
            assert pages_seen == expected_pages
            assert offset >= total


@e2e
class TestLiveBarOrderForRendering:
    def test_chart_data_descending_enables_reversed_rendering(
        self,
    ) -> None:
        _get_active_process_or_skip()
        client = ONPEClient()

        for eid in (10, 15, 12):
            candidates = client.get_candidates(eid)
            if len(candidates) < 2:
                continue
            names, values, _epcts = prepare_chart_data(
                candidates, n=len(candidates)
            )
            assert values == sorted(values, reverse=True)
            window = values[:10]
            reversed_window = window[::-1]
            assert reversed_window == sorted(reversed_window)
            assert reversed_window[-1] == max(window)
