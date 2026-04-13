from __future__ import annotations

from collections.abc import Sequence

from textual.widgets import Static
from textual_plotext import PlotextPlot

from .i18n import _


class ElectionChart(PlotextPlot):
    def __init__(
        self,
        title: str,
        election_id: int,
        **kwargs: object,
    ) -> None:
        super().__init__(**kwargs)  # type: ignore[arg-type]
        self.chart_title = title
        self.election_id = election_id

    def update_data(
        self,
        names: Sequence[str],
        values: Sequence[float | int],
        progress: float = 0.0,
    ) -> None:
        self.plt.clear_data()
        self.plt.title(self.chart_title)

        if names and values:
            self.plt.bar(names, values, orientation="horizontal")
        else:
            self.plt.title(self.chart_title + "\n" + _("Awaiting data..."))

        self.refresh()


class ProgressHeader(Static):
    def __init__(self, initial_text: str = "", **kwargs: object) -> None:
        super().__init__(initial_text, **kwargs)  # type: ignore[arg-type]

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
