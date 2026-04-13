## [2026-04-13] Task: T1 - Project Scaffolding

### uv project setup
- `uv init .` in existing git dir works fine — creates pyproject.toml, .python-version
- uv also creates README.md and main.py by default — DELETE these before committing
- Build backend: hatchling (uv default). Configured via `[tool.hatch.build.targets.wheel] packages = ["src/resultadosonpe"]`
- Dev deps go in `[dependency-groups] dev = [...]` — NOT `[project.optional-dependencies]`
- uv version: 0.11.6, textual>=8.2.3 installed, urllib3>=2.6.3, pytest-asyncio>=1.3.0

### ONPE API fixtures captured
- participantes-senadores: 35 parties (idEleccion=15)
- participantes-parlamento: 33 parties (idEleccion=12)
- totales-senadores and totales-parlamento: dicts (not lists)
- All 9 fixtures valid JSON with `success=True`

### Python 3.14 confirmed
- `import sys; sys.version_info[:2] == (3, 14)` ✓
- All imports OK: textual, urllib3, plotext, textual_plotext ✓

### pytest-asyncio version
- Got pytest-asyncio>=1.3.0 — this is a very new version. When writing tests that use async pilot, check if API changed from older versions.

### File paths
- src/resultadosonpe/__init__.py: `__version__ = "0.1.0"`
- src/resultadosonpe/__main__.py: `print("resultadosonpe")` (placeholder — will be updated in T8)
- tests/conftest.py: 23 bytes, exists
- tests/fixtures/: 9 JSON files

## [2026-04-13] Task: T3 - BDD Feature Files

### Feature files created
- **api_parsing.feature**: 5 scenarios
  - Parse presidential election candidates (36 candidates)
  - Parse congressional party results (35 parties)
  - Parse vote counting totals
  - Parse proceso electoral activo
  - Handle empty participantes response

- **data_transforms.feature**: 6 scenarios
  - Select top 10 candidates from presidential results
  - Select all when fewer than 10 results exist
  - Truncate long party names for display
  - Short party names are not truncated
  - Extract display name for presidential candidate
  - Format percentage for display

- **error_handling.feature**: 3 scenarios
  - API returns HTTP 204 No Content
  - API returns HTTP 500 Server Error
  - API connection timeout

### Total scenarios: 14
All feature files have valid Gherkin syntax (Feature:, Scenario:, Given, When, Then keywords)

### pytest-bdd conventions
- Feature files located in `features/` at project root
- `features/conftest.py` contains pytest-bdd configuration
- Step definitions will be implemented in T6 (features/test_api_parsing.py, etc.)
- Step definitions use `@given`, `@when`, `@then` decorators to bind to Gherkin steps
- Scenario names in .feature files must EXACTLY match test function/decorator names in step files

### Commit
- Committed with: "test(bdd): add BDD feature files for API parsing, transforms, and error handling"
- All files in features/ directory tracked by git

## [2026-04-13] Task: T2 - Data Models

### JSON shape and conversion patterns
- ONPE timestamp fields (`fechaProceso`, `fechaActualizacion`) are epoch milliseconds and must be converted via `datetime.fromtimestamp(ms / 1000)`.
- `totales` fixtures return a single object in `data` (dict), while participantes endpoints return lists.
- Presidential participantes include `nombreCandidato` and `dniCandidato`; senadores data omits those keys, so model fields must remain optional.

### TDD and parsing gotchas
- RED phase is correctly validated by import failure before model creation (`ModuleNotFoundError` for `resultadosonpe.models`).
- Direct `uv run python -c ...` imports require `PYTHONPATH=src` in this repo setup; tests handle import path using `sys.path.insert(0, str(pathlib.Path("src").resolve()))`.
- Fixture-driven model tests covered edge cases: empty participantes list, missing optional candidate fields, and timestamp conversion sanity.

## [2026-04-12] Task: T4 - Data Transforms with TDD

### Transform function behavior
- `top_n` must sort participantes by `total_votos_validos` descending because ONPE fixture order is ascending.
- `prepare_chart_data` should delegate sorting to `top_n`, then map labels via `extract_display_name` and values as integer vote totals.
- `truncate_name` uses ellipsis replacement with exact max length via `name[:max_len - 1] + "…"`.

### Name extraction conventions
- For presidential candidatos, display labels work best as surnames: use last word for 1-2 token names and last two words for longer names.
- For party-only rows (no `nombre_candidato`), use truncated `nombre_agrupacion_politica`.

### TDD workflow confirmation
- RED validated first with `ModuleNotFoundError: No module named 'resultadosonpe.transforms'` before implementation.
- Added 15 tests in `tests/test_transforms.py` covering empty/exact/fewer-than-N flows, truncation edges, candidate/party display extraction, formatting, and chart tuple output.

## [2026-04-12] Task: T5 - API Client with TDD tests

### API client design
- `ONPEClient` uses synchronous `urllib3.PoolManager` with retry policy: `Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])`.
- Required headers must be sent on every request (`Accept`, `Referer`, `User-Agent`) or ONPE may return HTML instead of JSON.
- API envelope validation is strict: when `success` is false, raise `ONPEAPIError` with API message.

### Error handling behavior
- HTTP 204 is a valid non-error response for some elections: `get_participantes` returns `[]` and `get_totales` returns `None`.
- HTTP 4xx/5xx raises `ONPEAPIError` with `status_code` and best-effort message extraction from response JSON.
- Transport failures (`urllib3.exceptions.HTTPError`, including timeouts) are wrapped as `ONPEAPIError(status_code=None)` to avoid leaking urllib3 internals.

### Testing conventions for API layer
- All HTTP interactions are mocked via injected `http` mock; tests never hit live ONPE endpoints.
- Keep fixture-based assertions aligned with BDD expectations (36 presidential participantes, typed model parsing).
- Verify request contract explicitly in tests (endpoint paths, headers, retry config) alongside parsing and error paths.

## [2026-04-12] Task: T6 - BDD Step Definitions

### pytest-bdd binding contract
- `scenarios("<feature>.feature")` in each `features/test_*.py` cleanly auto-generates scenario tests without relying on `features/conftest.py`.
- Step decorators must match feature text exactly (including punctuation and capitalization), especially quoted literals and ellipsis `…`.

### Shared state pattern for BDD steps
- A simple `context` fixture (`dict`) works well to carry raw payloads, parsed results, and captured exceptions between Given/When/Then.
- For parsing scenarios, capturing parse exceptions in `context["error"]` enables explicit `Then no error should be raised` assertions.

### Error-handling BDD approach
- For HTTP behavior scenarios, inject a mocked `http` into `ONPEClient(http=...)` and drive behavior through `client.get_participantes(...)`.
- Simulated timeout via `urllib3.exceptions.MaxRetryError` is wrapped by client logic as `ONPEAPIError(status_code=None)`.
- “No unhandled exception should propagate” can be validated by catching expected domain errors in step functions and asserting the handler path completed.

## [2026-04-12] Task: T7 - Election Bar Chart Widget

### plotext.text() gotcha
- `plt.text(x, y, label)` in plotext tries to parse the y-coordinate as a date string, causing `ValueError` if it doesn't match `%d/%m/%Y`. Cannot use `plt.text()` for arbitrary placeholder text.
- Workaround for empty data placeholder: use `plt.title("Chart Title\nEsperando datos...")` which renders in the title area without coordinate parsing.

### Textual Static widget content access
- In Textual 1.x, `Static.renderable` does not exist. Use `header.content` (a property) to access the current text content of a Static widget after calling `update()`.
- `Static.update(new_content)` sets `content` property immediately; can be verified in tests without waiting for a render cycle.

### Textual pilot testing conventions
- Avoid naming test app classes `TestApp` — pytest collects classes prefixed with `Test` as test classes and warns about `__init__`. Use `WidgetTestApp` or similar.
- `await pilot.pause()` ensures pending UI updates are processed before assertions.
- `pilot.app.query_one(WidgetClass)` is the standard way to access mounted widgets.

### PlotextPlot subclass pattern
- `PlotextPlot` provides `self.plt` for plotext operations and `self.refresh()` to trigger re-render.
- Always call `self.plt.clear_data()` FIRST before any chart update to prevent ghost data accumulation.
- Use `orientation="h"` for horizontal bar charts for readability with long candidate names.

### Test results
- 4 widget tests + 55 existing tests = 59 total, all passing.


## [2026-04-12] Task: T8 - Main TUI App with Auto-Refresh

### Textual worker + UI thread pattern
- In Textual 8.2.3, import decorator as `from textual import work` (not `from textual.worker import work`).
- Keep HTTP calls inside `@work(thread=True)` to avoid blocking the UI event loop (`ONPEClient` is synchronous via urllib3).
- Use `self.call_from_thread(...)` to route worker results/errors back to safe main-thread UI updates.

### Multi-widget update synchronization
- Updating the 3 election charts plus progress header inside `with self.batch_update():` avoids flicker and partial repaint states.
- `prepare_chart_data(participantes)` plugs directly into `ElectionChart.update_data(names, values, progress)`.
- For app-level progress, using presidential totals (`id=10`) with `format_timestamp(totales.fecha_actualizacion)` keeps header formatting consistent.

### App/test integration gotchas
- For package-layout repos (`src/`), ad-hoc `uv run python -c ...` checks may need `PYTHONPATH=src` unless package is installed.
- Pyright compatibility in Textual app class improved by marking class `@final`, using `@override` on `compose`/`action_quit`, and handling unused worker/timer return values explicitly via `_ = ...`.
- Async pilot test can safely verify `action_refresh()` by patching `resultadosonpe.app.ONPEClient`, invoking the action, and awaiting `worker.wait()`.
