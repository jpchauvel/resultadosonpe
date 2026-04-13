import pathlib
import sys
from unittest.mock import patch

import pytest
from textual.app import App
from textual.widgets import Button

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.widgets import (
    ElectionChart,
    NavigableChart,
    ProgressHeader,
)


class WidgetTestApp(App[None]):
    def compose(self):  # type: ignore[override]
        yield ElectionChart(title="Test Chart", election_id=10)
        yield ProgressHeader("Loading...")


class NavigableChartTestApp(App[None]):
    def compose(self):  # type: ignore[override]
        yield NavigableChart(
            title="Test Nav",
            election_id=99,
            chart_id="chart-test",
            id="nav-test",
        )


def _make_test_data(
    n: int,
) -> tuple[list[str], list[int], list[float]]:
    return (
        [f"Item {i}" for i in range(n)],
        list(range(n, 0, -1)),
        [round(100 * (n - i) / n, 2) for i in range(n)],
    )


def _chart_offset(chart: ElectionChart) -> int:
    return chart._offset


def _chart_window_size(chart: ElectionChart) -> int:
    return chart._window_size


def _chart_all_names(chart: ElectionChart) -> list[str]:
    return chart._all_names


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

        chart.update_data(["A", "B"], [50.5, 49.5], [55.0, 45.0])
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


@pytest.mark.asyncio
async def test_chart_paging_initial_window() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        await pilot.pause()

        assert _chart_offset(chart) == 0
        assert _chart_window_size(chart) >= 2
        assert len(_chart_all_names(chart)) == 20


@pytest.mark.asyncio
async def test_chart_scroll_right() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        ws = _chart_window_size(chart)
        chart.scroll_right()
        await pilot.pause()

        assert _chart_offset(chart) == ws


@pytest.mark.asyncio
async def test_chart_scroll_left() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        chart.scroll_right()
        chart.scroll_left()
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_chart_scroll_left_at_zero() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        chart.scroll_left()
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_chart_scroll_right_at_end() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(15)

        chart.update_data(names, values, pcts)
        ws = _chart_window_size(chart)
        chart.scroll_right()
        await pilot.pause()

        assert _chart_offset(chart) == 15 - ws


@pytest.mark.asyncio
async def test_chart_scroll_right_beyond_end() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(15)

        chart.update_data(names, values, pcts)
        ws = _chart_window_size(chart)
        chart.scroll_right()
        chart.scroll_right()
        chart.scroll_right()
        await pilot.pause()

        assert _chart_offset(chart) == 15 - ws


@pytest.mark.asyncio
async def test_chart_update_data_resets_offset() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        ws = _chart_window_size(chart)
        chart.scroll_right()
        assert _chart_offset(chart) == ws

        new_names, new_values, new_pcts = _make_test_data(12)
        chart.update_data(new_names, new_values, new_pcts)
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_chart_fewer_than_window() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names, values, pcts = _make_test_data(5)

        chart.update_data(names, values, pcts)
        chart.scroll_right()
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_chart_exact_window_size() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        ws = _chart_window_size(chart)
        names, values, pcts = _make_test_data(ws)

        chart.update_data(names, values, pcts)
        chart.scroll_right()
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_chart_has_next_has_prev() -> None:
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        ws = _chart_window_size(chart)
        names, values, pcts = _make_test_data(ws * 2)

        chart.update_data(names, values, pcts)
        await pilot.pause()

        assert chart.has_prev_page is False
        assert chart.has_next_page is True

        chart.scroll_right()
        await pilot.pause()

        assert chart.has_prev_page is True
        assert chart.has_next_page is False


@pytest.mark.asyncio
async def test_navigable_chart_mounts() -> None:
    async with NavigableChartTestApp().run_test() as pilot:
        nav = pilot.app.query_one(NavigableChart)
        await pilot.pause()

        assert len(nav.query(ElectionChart)) == 1
        assert len(nav.query(Button)) == 2


@pytest.mark.asyncio
async def test_navigable_chart_button_ids() -> None:
    async with NavigableChartTestApp().run_test() as pilot:
        nav = pilot.app.query_one(NavigableChart)
        left_btn = nav.query_one("#nav-left-chart-test", Button)
        right_btn = nav.query_one("#nav-right-chart-test", Button)
        await pilot.pause()

        assert left_btn.id == "nav-left-chart-test"
        assert right_btn.id == "nav-right-chart-test"


@pytest.mark.asyncio
async def test_navigable_chart_right_click() -> None:
    async with NavigableChartTestApp().run_test() as pilot:
        nav = pilot.app.query_one(NavigableChart)
        chart = nav.chart
        ws = _chart_window_size(chart)
        names, values, pcts = _make_test_data(ws * 3)

        chart.update_data(names, values, pcts)
        nav.update_button_states()
        await pilot.click("#nav-right-chart-test")
        await pilot.pause()

        assert _chart_offset(chart) == ws


@pytest.mark.asyncio
async def test_navigable_chart_left_click() -> None:
    async with NavigableChartTestApp().run_test() as pilot:
        nav = pilot.app.query_one(NavigableChart)
        chart = nav.chart
        names, values, pcts = _make_test_data(20)

        chart.update_data(names, values, pcts)
        nav.update_button_states()
        await pilot.click("#nav-right-chart-test")
        await pilot.click("#nav-left-chart-test")
        await pilot.pause()

        assert _chart_offset(chart) == 0


@pytest.mark.asyncio
async def test_navigable_chart_exposes_chart_property() -> None:
    async with NavigableChartTestApp().run_test() as pilot:
        nav = pilot.app.query_one(NavigableChart)
        await pilot.pause()

        assert isinstance(nav.chart, ElectionChart)


@pytest.mark.asyncio
async def test_chart_renders_bars_in_reversed_order() -> None:
    """Leading candidate (first in data) should be last in plt.bar args.

    plotext draws bars bottom-to-top, so reversing the window before
    passing it to plt.bar() places the leading candidate at the top.
    """
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names = ["Leader", "Second", "Third", "Fourth"]
        values = [1000, 800, 600, 400]
        pcts = [40.0, 30.0, 20.0, 10.0]

        with patch.object(chart.plt, "bar", wraps=chart.plt.bar) as spy:
            chart.update_data(names, values, pcts)
            await pilot.pause()

            spy.assert_called_once()
            rendered_names = list(spy.call_args[0][0])
            rendered_values = list(spy.call_args[0][1])

            assert rendered_names == names[::-1]
            assert rendered_values == values[::-1]
            assert rendered_names[-1] == "Leader"
            assert rendered_values[-1] == 1000


@pytest.mark.asyncio
async def test_chart_renders_pct_labels_over_bars() -> None:
    """Each bar should have a percentage label via plt.text()."""
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)
        names = ["Leader", "Second", "Third"]
        values = [1000, 800, 600]
        pcts = [40.0, 30.0, 20.0]

        with patch.object(chart.plt, "text", wraps=chart.plt.text) as spy:
            chart.update_data(names, values, pcts)
            await pilot.pause()

            assert spy.call_count == 3
            labels = [call.args[0] for call in spy.call_args_list]
            assert labels == [
                "20.00%",
                "30.00%",
                "40.00%",
            ]


@pytest.mark.asyncio
async def test_chart_no_pct_labels_without_pcts() -> None:
    """No plt.text() calls when pcts is empty."""
    async with WidgetTestApp().run_test() as pilot:
        chart = pilot.app.query_one(ElectionChart)

        with patch.object(chart.plt, "text", wraps=chart.plt.text) as spy:
            chart.update_data(["A", "B"], [100, 50])
            await pilot.pause()

            spy.assert_not_called()
