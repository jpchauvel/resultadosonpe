"""Widgets for the ONPE TUI application.

This module provides the UI components for displaying election results
and progress information using the Textual framework and plotext.
"""

from __future__ import annotations

from textual.widgets import Static
from textual_plotext import PlotextPlot


class ElectionChart(PlotextPlot):
    def __init__(self, title: str, election_id: int, **kwargs) -> None:
        super().__init__(**kwargs)
        self.chart_title = title
        self.election_id = election_id

    def update_data(
        self,
        names: list[str],
        values: list[float],
        progress: float = 0.0,
    ) -> None:
        self.plt.clear_data()
        self.plt.title(self.chart_title)

        if names and values:
            self.plt.bar(names, values, orientation="h")
        else:
            self.plt.title(self.chart_title + "\nEsperando datos...")

        self.refresh()


class ProgressHeader(Static):
    def __init__(self, initial_text: str = "", **kwargs) -> None:
        super().__init__(initial_text, **kwargs)

    def update_progress(
        self,
        proceso_nombre: str,
        actas_pct: float,
        contabilizadas: int,
        total_actas: int,
        last_update: str,
    ) -> None:
        if actas_pct == 0.0:
            self.update(
                f"[bold]{proceso_nombre}[/bold] | "
                f"Conteo no iniciado | "
                f"Actualizado: [bold]{last_update}[/bold]"
            )
        else:
            self.update(
                f"[bold]{proceso_nombre}[/bold] | "
                f"Actas: [bold]{contabilizadas}[/bold]/{total_actas} "
                f"([bold]{actas_pct:.1f}%[/bold]) | "
                f"Actualizado: [bold]{last_update}[/bold]"
            )
