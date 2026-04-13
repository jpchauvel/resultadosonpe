# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnknownParameterType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

from __future__ import annotations

import pathlib
import sys
from datetime import datetime
from unittest.mock import patch

import pytest

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.app import ElectionApp
from resultadosonpe.models import Participante, Totales
from resultadosonpe.widgets import ElectionChart


def _fake_participantes() -> list[Participante]:
    return [
        Participante(
            nombre_agrupacion_politica="AGRUPACIÓN A",
            codigo_agrupacion_politica=1,
            nombre_candidato="ANA PÉREZ",
            dni_candidato="00000001",
            total_votos_validos=1000,
            porcentaje_votos_validos=50.0,
            porcentaje_votos_emitidos=45.0,
        ),
        Participante(
            nombre_agrupacion_politica="AGRUPACIÓN B",
            codigo_agrupacion_politica=2,
            nombre_candidato="LUIS TORRES",
            dni_candidato="00000002",
            total_votos_validos=800,
            porcentaje_votos_validos=40.0,
            porcentaje_votos_emitidos=36.0,
        ),
    ]


def _fake_totales() -> Totales:
    return Totales(
        actas_contabilizadas=12.5,
        contabilizadas=1000,
        total_actas=8000,
        participacion_ciudadana=70.0,
        fecha_actualizacion=datetime(2026, 4, 13, 10, 30),
        total_votos_emitidos=20000,
        total_votos_validos=18000,
    )


def test_app_attributes_and_methods_present() -> None:
    app = ElectionApp()

    assert app.TITLE == "ONPE Resultados Electorales 2026"
    assert any(binding.key == "q" for binding in app.BINDINGS)
    assert any(binding.key == "r" for binding in app.BINDINGS)
    assert hasattr(app, "compose")
    assert hasattr(app, "on_mount")
    assert hasattr(app, "action_refresh")
    assert hasattr(app, "action_quit")


@pytest.mark.asyncio
async def test_app_mounts_with_three_election_charts() -> None:
    async with ElectionApp().run_test() as pilot:
        charts = pilot.app.query(ElectionChart)
        assert len(charts) == 3
        assert pilot.app.query_one("#chart-presidencial", ElectionChart) is not None
        assert pilot.app.query_one("#chart-senadores", ElectionChart) is not None
        assert pilot.app.query_one("#chart-parlamento", ElectionChart) is not None


@pytest.mark.asyncio
async def test_action_refresh_updates_without_crashing() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_participantes.return_value = _fake_participantes()
        mock_client.get_totales.return_value = _fake_totales()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()
            assert pilot.app.query_one("#chart-presidencial", ElectionChart) is not None
            assert pilot.app.query_one("#chart-senadores", ElectionChart) is not None
            assert pilot.app.query_one("#chart-parlamento", ElectionChart) is not None
