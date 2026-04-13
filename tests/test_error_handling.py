# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnknownParameterType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

from __future__ import annotations

import pathlib
import sys
from datetime import datetime
from unittest.mock import patch

import pytest
from urllib3.util import Retry

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.api_client import ONPEAPIError, ONPEClient
from resultadosonpe.app import ElectionApp
from resultadosonpe.models import Participante, Totales
from resultadosonpe.widgets import ElectionChart, ProgressHeader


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


def _fake_totales_zero_actas() -> Totales:
    return Totales(
        actas_contabilizadas=0.0,
        contabilizadas=0,
        total_actas=8000,
        participacion_ciudadana=0.0,
        fecha_actualizacion=datetime(2026, 4, 13, 8, 0),
        total_votos_emitidos=0,
        total_votos_validos=0,
    )


def test_api_client_has_retry_config() -> None:
    client = ONPEClient()
    retries = client.http.connection_pool_kw.get("retries")
    assert retries is not None
    assert isinstance(retries, Retry)
    assert retries.total == 3
    assert retries.backoff_factor == 0.5
    assert 500 in retries.status_forcelist  # type: ignore[operator]


@pytest.mark.asyncio
async def test_app_handles_all_api_errors() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_participantes.side_effect = ONPEAPIError("Server Error", 500)

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Conectando a ONPE" in content


@pytest.mark.asyncio
async def test_stale_indicator_after_failed_refresh() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value

        mock_client.get_participantes.return_value = _fake_participantes()
        mock_client.get_totales.return_value = _fake_totales()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Presidencial" in content

            mock_client.get_participantes.side_effect = ONPEAPIError(
                "Connection lost", None
            )

            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            content = str(progress.content)
            assert "desactualizados" in content


@pytest.mark.asyncio
async def test_rapid_refresh_no_crash() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_participantes.return_value = _fake_participantes()
        mock_client.get_totales.return_value = _fake_totales()

        async with ElectionApp().run_test() as pilot:
            for _ in range(5):
                await pilot.press("r")

            await pilot.pause()

            charts = pilot.app.query(ElectionChart)
            assert len(charts) == 3


@pytest.mark.asyncio
async def test_conteo_no_iniciado_on_zero_actas() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_participantes.return_value = _fake_participantes()
        mock_client.get_totales.return_value = _fake_totales_zero_actas()

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            progress = pilot.app.query_one("#progress", ProgressHeader)
            content = str(progress.content)
            assert "Conteo no iniciado" in content


@pytest.mark.asyncio
async def test_empty_participantes_shows_sin_datos() -> None:
    with patch("resultadosonpe.app.ONPEClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.get_participantes.return_value = []
        mock_client.get_totales.return_value = None

        async with ElectionApp().run_test() as pilot:
            worker = pilot.app.action_refresh()
            await worker.wait()
            await pilot.pause()

            chart = pilot.app.query_one("#chart-presidencial", ElectionChart)
            title = chart.plt.monitor.title
            assert "Sin datos a nivel nacional" in title
