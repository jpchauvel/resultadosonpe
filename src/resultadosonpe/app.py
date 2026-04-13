from __future__ import annotations

from typing import final, override

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.timer import Timer
from textual.widgets import Button, Footer, Header

from .api_client import ONPEAPIError, ONPEClient
from .i18n import _
from .models import Candidate, Totals
from .transforms import format_timestamp, prepare_chart_data
from .widgets import (
    ElectionChart,
    NavigableChart,
    ProgressHeader,
)


@final
class ElectionApp(App[None]):
    TITLE = "ONPE Election Results 2026"
    _loaded: bool = False
    _last_update_time: str = ""
    _timer: Timer | None = None
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "action_refresh", "Refresh"),
    ]

    @override
    def compose(self) -> ComposeResult:
        yield Header()
        yield ProgressHeader(_("Connecting..."), id="progress")
        yield Button(
            _("Refresh"),
            id="refresh-btn",
            variant="primary",
        )
        with VerticalScroll():
            yield NavigableChart(
                title=_("Presidential"),
                election_id=10,
                chart_id="chart-presidential",
                id="nav-presidential",
            )
            yield NavigableChart(
                title=_("Senators"),
                election_id=15,
                chart_id="chart-senators",
                id="nav-senators",
            )
            yield NavigableChart(
                title=_("Andean Parliament"),
                election_id=12,
                chart_id="chart-parliament",
                id="nav-parliament",
            )
        yield Footer()

    def on_mount(self) -> None:
        self._loaded: bool = False
        self._last_update_time: str = ""
        self._timer = self.set_interval(60, self.action_refresh)
        self.action_refresh()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "refresh-btn":
            self.action_refresh()

    @work(thread=True)
    def action_refresh(self) -> None:
        try:
            client = ONPEClient()
            results: dict[
                int,
                tuple[list[Candidate], Totals | None],
            ] = {}
            for election_id in (10, 15, 12):
                candidates = client.get_candidates(election_id)
                totals = client.get_totals(election_id)
                results[election_id] = (candidates, totals)
        except ONPEAPIError as exc:
            self.call_from_thread(self._update_error, str(exc))
            return

        self.call_from_thread(self._update_charts, results)

    def refresh_data(self) -> None:
        self.action_refresh()

    def _update_charts(
        self,
        results: dict[
            int,
            tuple[list[Candidate], Totals | None],
        ],
    ) -> None:
        self._loaded = True
        with self.batch_update():
            chart_map: dict[int, tuple[str, ElectionChart]] = {
                10: (
                    "presidential",
                    self.query_one(
                        "#chart-presidential",
                        ElectionChart,
                    ),
                ),
                15: (
                    "senators",
                    self.query_one(
                        "#chart-senators",
                        ElectionChart,
                    ),
                ),
                12: (
                    "parliament",
                    self.query_one(
                        "#chart-parliament",
                        ElectionChart,
                    ),
                ),
            }

            for eid, (suffix, chart) in chart_map.items():
                candidates, totals = results.get(eid, ([], None))
                names, values = prepare_chart_data(
                    candidates, n=len(candidates)
                )
                progress = totals.tallied_records_pct if totals else 0.0
                if not candidates:
                    chart.update_data([], [], 0.0)
                    no_data = _("No nationwide data")
                    chart.plt.title(chart.chart_title + "\n" + no_data)
                    chart.refresh()
                else:
                    chart.update_data(names, values, progress)
                nav = self.query_one(
                    f"#nav-{suffix}",
                    NavigableChart,
                )
                nav.update_button_states()

            progress_header = self.query_one("#progress", ProgressHeader)
            _candidates, presidential_totals = results.get(10, ([], None))
            if presidential_totals is None:
                progress_header.update(
                    _("Presidential") + " | " + _("Awaiting data...")
                )
            else:
                self._last_update_time = (
                    presidential_totals.last_updated.strftime("%H:%M:%S")
                )
                progress_header.update_progress(
                    process_name=_("Presidential"),
                    records_pct=(presidential_totals.tallied_records_pct),
                    tallied_count=(presidential_totals.tallied_count),
                    total_records=(presidential_totals.total_records),
                    last_update=format_timestamp(
                        presidential_totals.last_updated
                    ),
                )

    def _update_error(self, msg: str) -> None:
        progress_header = self.query_one("#progress", ProgressHeader)
        if self._loaded:
            progress_header.update(
                f"\u26a0 {_('Stale data')}"
                f" | {_('last update:')}"
                f" {self._last_update_time}"
                f" | {_('Error:')} {msg}"
            )
        else:
            progress_header.update(_("Connecting to ONPE..."))

    @override
    async def action_quit(self) -> None:
        self.exit()
