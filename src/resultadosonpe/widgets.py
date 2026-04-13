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
        values: list[int],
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
        self.update(
            f"{proceso_nombre} | Actas: {contabilizadas}/{total_actas}"
            f" ({actas_pct:.1f}%) | Actualizado: {last_update}"
        )
