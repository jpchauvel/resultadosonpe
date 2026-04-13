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
from resultadosonpe.models import Participante, Totales
from resultadosonpe.transforms import prepare_chart_data


def test_full_pipeline_presidential() -> None:
    data = json.load(open("tests/fixtures/onpe-api-participantes-presidencial.json"))
    participants = [Participante.from_dict(d) for d in data["data"]]
    names, values = prepare_chart_data(participants, n=10)
    assert len(names) == 10
    assert len(values) == 10
    assert all(isinstance(v, (int, float)) for v in values)
    assert values[0] >= values[-1]


def test_full_pipeline_all_elections() -> None:
    for fixture, election_name in [
        ("tests/fixtures/onpe-api-participantes-senadores.json", "senadores"),
        (
            "tests/fixtures/onpe-api-participantes-parlamento.json",
            "parlamento",
        ),
    ]:
        data = json.load(open(fixture))
        participants = [Participante.from_dict(d) for d in data["data"]]
        names, values = prepare_chart_data(participants, n=10)
        assert len(names) <= 10, f"{election_name}: too many names"
        assert len(names) == len(values), f"{election_name}: mismatch"


@pytest.mark.asyncio
async def test_app_mounts_with_mocked_client() -> None:
    mock_client = MagicMock()
    mock_client.get_participantes.side_effect = ONPEAPIError(
        "API unavailable", status_code=503
    )

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(delay=0.5)
            assert app.is_running


@pytest.mark.asyncio
async def test_refresh_cycle_with_mocked_data() -> None:
    pres_data = json.load(
        open("tests/fixtures/onpe-api-participantes-presidencial.json")
    )
    tot_data = json.load(open("tests/fixtures/onpe-api-totales-presidencial.json"))
    sen_data = json.load(open("tests/fixtures/onpe-api-participantes-senadores.json"))
    parl_data = json.load(open("tests/fixtures/onpe-api-participantes-parlamento.json"))

    pres_participants = [Participante.from_dict(d) for d in pres_data["data"]]
    sen_participants = [Participante.from_dict(d) for d in sen_data["data"]]
    parl_participants = [Participante.from_dict(d) for d in parl_data["data"]]
    totales = Totales.from_dict(tot_data["data"])

    mock_client = MagicMock()
    mock_client.get_totales.return_value = totales
    mock_client.get_participantes.side_effect = lambda eid: {
        10: pres_participants,
        15: sen_participants,
        12: parl_participants,
    }.get(eid, [])

    with patch("resultadosonpe.app.ONPEClient", return_value=mock_client):
        app = ElectionApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(delay=1.0)
            await pilot.press("r")
            await pilot.pause(delay=1.0)
            assert app.is_running
