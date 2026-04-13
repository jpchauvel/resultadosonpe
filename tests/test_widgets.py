# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportAny=false, reportMissingTypeArgument=false, reportGeneralTypeIssues=false, reportUnusedImport=false

import pathlib
import sys

import pytest
from textual.app import App

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.widgets import ElectionChart, ProgressHeader


class WidgetTestApp(App):
    def compose(self):
        yield ElectionChart(title="Test Chart", election_id=10)
        yield ProgressHeader("Cargando...")


@pytest.mark.asyncio
async def test_mount_widgets():
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        assert chart is not None
        header = pilot.app.query_one(ProgressHeader)
        assert header is not None


@pytest.mark.asyncio
async def test_update_data_with_data():
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        chart.update_data(["Candidato A", "Candidato B"], [5000, 3000], 75.0)
        assert chart.chart_title == "Test Chart"
        assert chart.election_id == 10


@pytest.mark.asyncio
async def test_update_data_empty():
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        chart.update_data([], [], 0.0)
        assert chart is not None


@pytest.mark.asyncio
async def test_progress_header_update():
    async with WidgetTestApp().run_test() as pilot:
        header = pilot.app.query_one(ProgressHeader)
        header.update_progress("Test Proceso", 42.5, 40000, 92766, "12/04/2026 19:00")
        await pilot.pause()
        content = str(header.content)
        assert "40000/92766" in content
        assert "42.5%" in content
        assert "Test Proceso" in content
