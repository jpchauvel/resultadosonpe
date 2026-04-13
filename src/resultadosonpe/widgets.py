from __future__ import annotations

from collections.abc import Sequence
from typing import Any, ClassVar, override

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.events import Resize
from textual.widgets import Button, Static
from textual_plotext import PlotextPlot

from .i18n import _


class ElectionChart(PlotextPlot):
    _PLOT_OVERHEAD: int = 4
    _ROWS_PER_BAR: int = 2
    _MIN_BARS: int = 2

    def __init__(
        self,
        title: str,
        election_id: int,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.chart_title: str = title
        self.election_id: int = election_id
        self._all_names: list[str] = []
        self._all_values: list[float | int] = []
        self._all_pcts: list[float] = []
        self._offset: int = 0

    @property
    def _window_size(self) -> int:
        height = self.size.height
        if height <= 0:
            return self._MIN_BARS
        bars = (height - self._PLOT_OVERHEAD) // self._ROWS_PER_BAR
        return max(self._MIN_BARS, bars)

    def update_data(
        self,
        names: Sequence[str],
        values: Sequence[float | int],
        pcts: Sequence[float] = (),
    ) -> None:
        self._all_names = list(names)
        self._all_values = list(values)
        self._all_pcts = list(pcts)
        self._offset = 0
        self._render_window()

    def _render_window(self) -> None:
        end = self._offset + self._window_size
        window_names = self._all_names[self._offset : end]
        window_values = self._all_values[self._offset : end]
        window_pcts = self._all_pcts[self._offset : end]
        total = len(self._all_names)
        self.plt.clear_data()
        if window_names and window_values:
            start_label = self._offset + 1
            end_label = min(self._offset + self._window_size, total)
            self.plt.title(
                f"{self.chart_title} ({start_label}-{end_label} / {total})"
            )
            reversed_names = window_names[::-1]
            reversed_values = window_values[::-1]
            reversed_pcts = window_pcts[::-1]
            self.plt.bar(
                reversed_names,
                reversed_values,
                orientation="horizontal",
            )
            if reversed_pcts:
                max_val = max(reversed_values)
                offset = max_val * 0.02 if max_val else 0
                for i, pct in enumerate(reversed_pcts):
                    self.plt.text(
                        f"{pct:.2f}%",
                        x=reversed_values[i] + offset,
                        y=i + 1,
                        alignment="left",
                    )
                self.plt.xlim(0, max(reversed_values) * 1.15)
        else:
            self.plt.title(self.chart_title + "\n" + _("Awaiting data..."))
        self.refresh()

    def scroll_right(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        max_offset = max(0, len(self._all_names) - self._window_size)
        self._offset = min(self._offset + self._window_size, max_offset)
        self._render_window()

    def scroll_left(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        self._offset = max(0, self._offset - self._window_size)
        self._render_window()

    @property
    def has_next_page(self) -> bool:
        return self._offset + self._window_size < len(self._all_names)

    @property
    def has_prev_page(self) -> bool:
        return self._offset > 0

    def on_resize(self, event: Resize) -> None:
        del event
        if self._all_names:
            max_offset = max(0, len(self._all_names) - self._window_size)
            self._offset = min(self._offset, max_offset)
            self._render_window()


class NavigableChart(Horizontal):
    """Chart with left/right paging buttons."""

    DEFAULT_CSS: ClassVar[str] = """
    NavigableChart {
        height: 1fr;
        width: 1fr;
    }
    NavigableChart > Button {
        width: 3;
        min-width: 3;
        height: 100%;
    }
    NavigableChart > ElectionChart {
        width: 1fr;
    }
    """

    def __init__(
        self,
        title: str,
        election_id: int,
        chart_id: str,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._title: str = title
        self._election_id: int = election_id
        self._chart_id: str = chart_id

    @override
    def compose(self) -> ComposeResult:
        yield Button(
            "\u25c0",
            id=f"nav-left-{self._chart_id}",
            disabled=True,
        )
        yield ElectionChart(
            title=self._title,
            election_id=self._election_id,
            id=self._chart_id,
        )
        yield Button(
            "\u25b6",
            id=f"nav-right-{self._chart_id}",
            disabled=True,
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id or ""
        chart = self.query_one(f"#{self._chart_id}", ElectionChart)
        if btn_id.startswith("nav-left-"):
            chart.scroll_left()
            event.stop()
        elif btn_id.startswith("nav-right-"):
            chart.scroll_right()
            event.stop()
        self._update_button_states(chart)

    def _update_button_states(self, chart: ElectionChart) -> None:
        left_btn = self.query_one(f"#nav-left-{self._chart_id}", Button)
        right_btn = self.query_one(f"#nav-right-{self._chart_id}", Button)
        left_btn.disabled = not chart.has_prev_page
        right_btn.disabled = not chart.has_next_page

    def update_button_states(self) -> None:
        chart = self.query_one(f"#{self._chart_id}", ElectionChart)
        self._update_button_states(chart)

    @property
    def chart(self) -> ElectionChart:
        return self.query_one(f"#{self._chart_id}", ElectionChart)


class ProgressHeader(Static):
    def __init__(
        self,
        initial_text: str = "",
        **kwargs: Any,
    ) -> None:
        super().__init__(initial_text, **kwargs)

    def update_progress(
        self,
        process_name: str,
        records_pct: float,
        tallied_count: int,
        total_records: int,
        last_update: str,
    ) -> None:
        if records_pct == 0.0:
            self.update(
                f"[bold]{process_name}[/bold] | "
                f"{_('Counting not started')} | "
                f"{_('Updated:')} "
                f"[bold]{last_update}[/bold]"
            )
        else:
            self.update(
                f"[bold]{process_name}[/bold] | "
                f"{_('Records:')} "
                f"[bold]{tallied_count}[/bold]"
                f"/{total_records} "
                f"([bold]{records_pct:.1f}%[/bold]) | "
                f"{_('Updated:')} "
                f"[bold]{last_update}[/bold]"
            )
