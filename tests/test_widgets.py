import pathlib
import sys

import pytest
from textual.app import App

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.widgets import (
    ElectionChart,
    ProgressHeader,
)


class WidgetTestApp(App):  # type: ignore[type-arg]
    def compose(self):  # type: ignore[override]
        yield ElectionChart(title="Test Chart", election_id=10)
        yield ProgressHeader("Loading...")


@pytest.mark.asyncio
async def test_mount_widgets() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        header = pilot.app.query_one(ProgressHeader)
        await pilot.pause()

        assert chart is not None
        assert header is not None
        assert chart.chart_title == "Test Chart"
        assert chart.election_id == 10
        assert str(header.content) == "Loading..."


@pytest.mark.asyncio
async def test_update_data_with_data() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)

        chart.update_data(["A", "B"], [50.5, 49.5])
        await pilot.pause()

        assert chart.chart_title == "Test Chart"
        assert chart.election_id == 10


@pytest.mark.asyncio
async def test_update_data_empty() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)

        chart.update_data([], [])
        await pilot.pause()

        assert chart is not None


@pytest.mark.asyncio
async def test_progress_header_update() -> None:
    async with WidgetTestApp().run_test() as pilot:
        header = pilot.app.query_one(ProgressHeader)

        header.update_progress(
            "Test Process",
            42.5,
            40000,
            92766,
            "12/04/2026 19:00",
        )
        await pilot.pause()

        content = str(header.content)
        assert "40000" in content
        assert "92766" in content
        assert "42.5%" in content
        assert "Test Process" in content
        assert "12/04/2026 19:00" in content
        assert "[bold]" in content
