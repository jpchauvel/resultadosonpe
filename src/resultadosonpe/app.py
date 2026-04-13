from __future__ import annotations

from typing import final, override

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Footer, Header

from .api_client import ONPEAPIError, ONPEClient
from .models import Participante, Totales
from .transforms import format_timestamp, prepare_chart_data
from .widgets import ElectionChart, ProgressHeader


@final
class ElectionApp(App[None]):
    TITLE = "ONPE Resultados Electorales 2026"
    BINDINGS = [
        Binding("q", "quit", "Salir"),
        Binding("r", "action_refresh", "Actualizar"),
    ]

    @override
    def compose(self) -> ComposeResult:
        yield Header()
        yield ProgressHeader("Conectando...", id="progress")
        with VerticalScroll():
            yield ElectionChart(
                title="Presidencial",
                election_id=10,
                id="chart-presidencial",
            )
            yield ElectionChart(
                title="Senadores",
                election_id=15,
                id="chart-senadores",
            )
            yield ElectionChart(
                title="Parlamento Andino",
                election_id=12,
                id="chart-parlamento",
            )
        yield Footer()

    def on_mount(self) -> None:
        self._loaded: bool = False
        _ = self.set_interval(30, self.action_refresh)
        _ = self.action_refresh()

    @work(thread=True)
    def action_refresh(self) -> None:
        try:
            client = ONPEClient()
            results: dict[int, tuple[list[Participante], Totales | None]] = {}
            for election_id in (10, 15, 12):
                participantes = client.get_participantes(election_id)
                totales = client.get_totales(election_id)
                results[election_id] = (participantes, totales)
        except ONPEAPIError as exc:
            self.call_from_thread(self._update_error, str(exc))
            return

        self.call_from_thread(self._update_charts, results)

    def refresh_data(self) -> None:
        _ = self.action_refresh()

    def _update_charts(
        self,
        results: dict[int, tuple[list[Participante], Totales | None]],
    ) -> None:
        self._loaded = True
        with self.batch_update():
            chart_map = {
                10: self.query_one("#chart-presidencial", ElectionChart),
                15: self.query_one("#chart-senadores", ElectionChart),
                12: self.query_one("#chart-parlamento", ElectionChart),
            }

            for election_id, chart in chart_map.items():
                participantes, totales = results.get(election_id, ([], None))
                names, values = prepare_chart_data(participantes)
                progress = totales.actas_contabilizadas if totales else 0.0
                if not participantes:
                    chart.update_data([], [], 0.0)
                    chart.plt.title(chart.chart_title + "\nSin datos a nivel nacional")
                    chart.refresh()
                else:
                    chart.update_data(names, values, progress)

            progress_header = self.query_one("#progress", ProgressHeader)
            _, presidential_totales = results.get(10, ([], None))
            if presidential_totales is None:
                progress_header.update("Presidencial | Esperando datos...")
            else:
                progress_header.update_progress(
                    proceso_nombre="Presidencial",
                    actas_pct=presidential_totales.actas_contabilizadas,
                    contabilizadas=presidential_totales.contabilizadas,
                    total_actas=presidential_totales.total_actas,
                    last_update=format_timestamp(
                        presidential_totales.fecha_actualizacion
                    ),
                )

    def _update_error(self, msg: str) -> None:
        progress_header = self.query_one("#progress", ProgressHeader)
        if self._loaded:
            progress_header.update(f"⚠ Datos desactualizados | Error: {msg}")
        else:
            progress_header.update("Conectando a ONPE...")

    @override
    async def action_quit(self) -> None:
        self.exit()
