# ONPE Electoral Results TUI Application

## TL;DR

> **Quick Summary**: Build a Python 3.14 terminal app using Textual + textual-plotext + urllib3 that displays real-time Peruvian election results from ONPE's API with live-updating bar charts for Presidential, Senadores, and Parlamento Andino races.
>
> **Deliverables**:
> - `uv`-managed Python 3.14 project with all dependencies
> - API client module (urllib3) hitting ONPE's live backend
> - Data models and transform layer with TDD (pytest) + BDD (pytest-bdd)
> - Textual TUI app with 3 bar charts (top 10 per election), actas progress, auto-refresh
> - Full test suite: unit tests, BDD feature files, Textual pilot UI tests
>
> **Estimated Effort**: Medium (8-12 tasks, ~3 waves)
> **Parallel Execution**: YES - 3 waves
> **Critical Path**: Task 1 (scaffold) → Task 2 (models) → Task 5 (API client) → Task 8 (TUI app) → Task 10 (integration) → F1-F4

---

## Context

### Original Request
Build a Python 3.14 terminal app with Textual library for TUI and urllib3 for getting RESTful contents in real time from https://resultadoelectoral.onpe.gob.pe to get the ongoing presidential and congress vote counting in real time by ONPE. Present several bar graphs on TUI with the ongoing electoral vote counting. Include TDD and BDD. Use `uv` for everything.

### Interview Summary
**Key Discussions**:
- **API Discovery**: Full ONPE API mapped via Playwright network capture — 7 endpoints discovered, all GET, JSON responses confirmed
- **Display Strategy**: User chose "Top 10 only per chart" — show top 10 candidates/parties per bar chart, all charts visible in a scrollable layout
- **Test Strategy**: User chose TDD with pytest + BDD with pytest-bdd for business logic, Textual's built-in pilot for UI testing
- **Package Management**: User explicitly chose `uv` for ALL operations (no pip, no poetry)
- **Election IDs**: 10=Presidencial, 15=Senadores único, 14=Senadores múltiple (204), 13=Diputados (204), 12=Parlamento Andino

**Research Findings**:
- **urllib3 + headers**: API returns JSON when `Accept: application/json`, `Referer: https://resultadoelectoral.onpe.gob.pe/` headers are sent. Without them, returns HTML (Angular SPA shell)
- **textual-plotext**: Must use `plt.clear_data()` → `plt.bar()` → `widget.refresh()` pattern. `batch_update()` for multiple simultaneous chart updates
- **Blocking HTTP in TUI**: Must use Textual's `run_worker()` or `@work(thread=True)` — urllib3 is synchronous and will freeze the TUI event loop
- **Timestamp format**: `fechaActualizacion` is epoch milliseconds, must divide by 1000
- **Data sorted ascending**: API returns candidates sorted by votes ascending — must reverse for top-N display
- **plotext cap**: textual-plotext requires `plotext>=5.2.8,<6.0.0`

### Metis Review
**Identified Gaps** (addressed):
- **36 candidates screen fit**: Resolved — user chose Top 10 per chart
- **Party name truncation**: Default applied — use candidate surname for Presidential, truncate party names at 25 chars for congressional
- **BDD scope**: Resolved — pytest-bdd for business logic, Textual pilot for UI
- **Blocking HTTP**: Enforce `run_worker()` from day one
- **API unreachable**: Default — show last good data + stale indicator + auto-retry
- **HTTP 204 handling**: Graceful — show "Data not available at national level" for elections 13, 14

---

## Work Objectives

### Core Objective
Create a real-time terminal dashboard that fetches and displays ONPE Peruvian election results with auto-refreshing bar charts, built with TDD/BDD methodology.

### Concrete Deliverables
- `pyproject.toml` with all deps managed by `uv`
- `src/resultadosonpe/` package: `api_client.py`, `models.py`, `transforms.py`, `app.py`, `__main__.py`
- `tests/` directory: `test_models.py`, `test_api_client.py`, `test_transforms.py`, `test_app.py`
- `tests/fixtures/` with captured ONPE JSON responses as frozen test data
- `features/` directory with `.feature` BDD files and `steps/` implementations
- Working TUI app launchable via `uv run python -m resultadosonpe`

### Definition of Done
- [ ] `uv run pytest` passes all unit + BDD tests with 0 failures
- [ ] `uv run python -m resultadosonpe` launches TUI, shows 3 bar charts, auto-refreshes
- [ ] App handles API errors gracefully (no crashes on 500, 204, timeout, network down)
- [ ] All charts show top 10 entries sorted by votes descending

### Must Have
- Bar chart for Presidential race (top 10 candidates by `porcentajeVotosValidos`)
- Bar chart for Senadores distrito único (top 10 parties)
- Bar chart for Parlamento Andino (top 10 parties)
- Actas counting progress indicator (% contabilizadas)
- Auto-refresh every 30 seconds using `set_interval()`
- Non-blocking HTTP via Textual `run_worker()` / `@work(thread=True)`
- Last update timestamp display (from `fechaActualizacion`)
- Keyboard: `q` to quit, `r` to force refresh
- TDD: All data layer code test-first with pytest
- BDD: Feature files for API parsing, data transforms, error handling via pytest-bdd
- All tests use frozen JSON fixtures, NEVER hit live API

### Must NOT Have (Guardrails)
- NO district-level drill-down (elections 13, 14 are out of scope)
- NO historical data tracking or persistence
- NO export functionality (CSV, PDF, etc.)
- NO web UI or Docker
- NO CI/CD pipeline
- NO `pip`, `poetry`, or any tool other than `uv` for package management
- NO logging frameworks beyond Python's built-in `logging`
- NO CLI argument parsing libraries (argparse at most for `--help`)
- NO abstractions for "future election types" — build for the 5 known elections only
- NO `self.app.refresh()` for chart updates — MUST use `widget.refresh()` on specific PlotextPlot instances
- NO direct HTTP calls in Textual's main thread — MUST use `run_worker()`

---

## Verification Strategy (MANDATORY)

> **ZERO HUMAN INTERVENTION** - ALL verification is agent-executed. No exceptions.
> Acceptance criteria requiring "user manually tests/confirms" are FORBIDDEN.

### Test Decision
- **Infrastructure exists**: NO (greenfield — will be set up in Task 1)
- **Automated tests**: YES (TDD + BDD)
- **Frameworks**: pytest + pytest-bdd + textual (testing pilot)
- **TDD workflow**: RED (failing test) → GREEN (minimal impl) → REFACTOR
- **BDD workflow**: Feature file → Step definitions → Implementation

### QA Policy
Every task MUST include agent-executed QA scenarios.
Evidence saved to `.sisyphus/evidence/task-{N}-{scenario-slug}.{ext}`.

- **API Client**: Use Bash — `uv run pytest` against fixture data
- **Data Models**: Use Bash — `uv run pytest` with assertion on parsed fields
- **TUI App**: Use Bash — `uv run pytest tests/test_app.py` using Textual's async pilot
- **Integration**: Use interactive_bash (tmux) — launch app, verify it renders, send keystrokes, capture output
- **BDD**: Use Bash — `uv run pytest --co -q features/` to verify feature discovery, `uv run pytest features/` to run

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Foundation — start immediately, all independent):
├── Task 1: Project scaffolding with uv [quick]
├── Task 2: Data models + TDD tests [deep]
├── Task 3: BDD feature files for business logic [quick]

Wave 2 (Core modules — after Wave 1):
├── Task 4: Data transforms + TDD tests (depends: 2) [deep]
├── Task 5: API client + TDD tests (depends: 1, 2) [deep]
├── Task 6: BDD step definitions (depends: 2, 3, 4, 5) [unspecified-high]

Wave 3 (TUI + Integration — after Wave 2):
├── Task 7: Election bar chart widget (depends: 2, 4) [visual-engineering]
├── Task 8: Main TUI app with auto-refresh (depends: 5, 7) [deep]
├── Task 9: Error handling, edge cases, polish (depends: 8) [unspecified-high]
├── Task 10: Integration test + full app smoke test (depends: 8, 9) [unspecified-high]

Wave FINAL (After ALL tasks — 4 parallel reviews, then user okay):
├── Task F1: Plan compliance audit (oracle)
├── Task F2: Code quality review (unspecified-high)
├── Task F3: Real manual QA (unspecified-high)
└── Task F4: Scope fidelity check (deep)
-> Present results -> Get explicit user okay
```

### Dependency Matrix

| Task | Depends On | Blocks | Wave |
|------|-----------|--------|------|
| 1 (Scaffold) | — | 5, 6, 7, 8 | 1 |
| 2 (Models) | — | 4, 5, 6, 7 | 1 |
| 3 (BDD features) | — | 6 | 1 |
| 4 (Transforms) | 2 | 6, 7 | 2 |
| 5 (API client) | 1, 2 | 6, 8 | 2 |
| 6 (BDD steps) | 2, 3, 4, 5 | 10 | 2 |
| 7 (Chart widget) | 2, 4 | 8 | 3 |
| 8 (Main TUI) | 5, 7 | 9, 10 | 3 |
| 9 (Error handling) | 8 | 10 | 3 |
| 10 (Integration) | 8, 9 | F1-F4 | 3 |
| F1-F4 (Reviews) | 10 | — | FINAL |

Critical Path: T1 → T5 → T8 → T9 → T10 → F1-F4 → user okay

### Agent Dispatch Summary

- **Wave 1**: **3 tasks** — T1 → `quick`, T2 → `deep`, T3 → `quick`
- **Wave 2**: **3 tasks** — T4 → `deep`, T5 → `deep`, T6 → `unspecified-high`
- **Wave 3**: **4 tasks** — T7 → `visual-engineering`, T8 → `deep`, T9 → `unspecified-high`, T10 → `unspecified-high`
- **FINAL**: **4 tasks** — F1 → `oracle`, F2 → `unspecified-high`, F3 → `unspecified-high`, F4 → `deep`

---

## TODOs

- [ ] 1. Project Scaffolding with UV

  **What to do**:
  - Run `uv init --python 3.14 .` in the existing project directory (which already has `.git`)
  - Add runtime dependencies: `uv add textual textual-plotext "plotext>=5.2.8,<6" urllib3`
  - Add dev dependencies: `uv add --dev pytest pytest-bdd pytest-asyncio`
  - Create `.gitignore` with Python/uv patterns (`.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.sisyphus/evidence/`)
  - Create `.python-version` file with `3.14`
  - Create source package structure: `src/resultadosonpe/__init__.py`, `src/resultadosonpe/__main__.py` (minimal: `print("resultadosonpe")`)
  - Create `tests/__init__.py`, `tests/conftest.py` (empty/minimal)
  - Move/copy the captured JSON files from project root to `tests/fixtures/`: `onpe-api-proceso-activo.json`, `onpe-api-elecciones.json`, `onpe-api-totales-presidencial.json`, `onpe-api-participantes-presidencial.json`, `onpe-api-totales-diputados.json`
  - Also capture and add missing fixtures by running curl: `onpe-api-participantes-senadores.json` (idEleccion=15), `onpe-api-participantes-parlamento.json` (idEleccion=12), `onpe-api-totales-senadores.json` (idEleccion=15), `onpe-api-totales-parlamento.json` (idEleccion=12)
  - Verify: `uv run python -c "import textual; import urllib3; import plotext; import textual_plotext; print('ALL IMPORTS OK')"`
  - Verify: `uv run pytest --co -q` shows test collection works (0 tests is fine at this stage)
  - Delete the original JSON capture files from project root after copying to fixtures
  - Delete the `onpe-network-requests.txt` from project root (research artifact, no longer needed)

  **Must NOT do**:
  - Do NOT use `pip`, `poetry`, or `conda`
  - Do NOT create a `--lib` or `--package` layout — use default `uv init .` with `src/` layout configured via `[tool.setuptools]` or `[project]` in pyproject.toml
  - Do NOT add unnecessary dependencies (no click, no rich standalone, no httpx)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Scaffolding is straightforward file creation and shell commands
  - **Skills**: []
  - **Skills Evaluated but Omitted**:
    - `git-master`: Not needed — no complex git operations, just file creation

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 2, 3)
  - **Blocks**: Tasks 5, 6, 7, 8 (need project structure and deps)
  - **Blocked By**: None (can start immediately)

  **References**:

  **Pattern References**:
  - `/Users/hellhound/projects/mine/resultadosonpe/onpe-api-proceso-activo.json` — Fixture file to copy to `tests/fixtures/`
  - `/Users/hellhound/projects/mine/resultadosonpe/onpe-api-elecciones.json` — Fixture file to copy
  - `/Users/hellhound/projects/mine/resultadosonpe/onpe-api-totales-presidencial.json` — Fixture file to copy
  - `/Users/hellhound/projects/mine/resultadosonpe/onpe-api-participantes-presidencial.json` — Fixture file to copy
  - `/Users/hellhound/projects/mine/resultadosonpe/onpe-api-totales-diputados.json` — Fixture file to copy

  **External References**:
  - UV docs: `uv init`, `uv add`, `uv run` — https://docs.astral.sh/uv/
  - textual-plotext requires `plotext>=5.2.8,<6.0.0` — pin this explicitly

  **API Endpoints to capture as fixtures** (use curl with proper headers):
  ```
  curl -s -H 'Accept: application/json' -H 'Referer: https://resultadoelectoral.onpe.gob.pe/' -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' 'https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=15&tipoFiltro=eleccion' > tests/fixtures/onpe-api-participantes-senadores.json
  curl -s -H 'Accept: application/json' -H 'Referer: https://resultadoelectoral.onpe.gob.pe/' -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' 'https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/participantes?idEleccion=12&tipoFiltro=eleccion' > tests/fixtures/onpe-api-participantes-parlamento.json
  curl -s -H 'Accept: application/json' -H 'Referer: https://resultadoelectoral.onpe.gob.pe/' -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' 'https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/totales?idEleccion=15&tipoFiltro=eleccion' > tests/fixtures/onpe-api-totales-senadores.json
  curl -s -H 'Accept: application/json' -H 'Referer: https://resultadoelectoral.onpe.gob.pe/' -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' 'https://resultadoelectoral.onpe.gob.pe/presentacion-backend/resumen-general/totales?idEleccion=12&tipoFiltro=eleccion' > tests/fixtures/onpe-api-totales-parlamento.json
  ```

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: UV project initializes correctly
    Tool: Bash
    Preconditions: Working directory is /Users/hellhound/projects/mine/resultadosonpe
    Steps:
      1. Run: uv run python -c "import textual; import urllib3; import plotext; import textual_plotext; print('ALL IMPORTS OK')"
      2. Assert stdout contains "ALL IMPORTS OK"
      3. Run: uv run python -c "import sys; assert sys.version_info[:2] == (3, 14), f'Wrong Python: {sys.version_info}'; print('PYTHON 3.14 OK')"
      4. Assert stdout contains "PYTHON 3.14 OK"
    Expected Result: Both commands exit 0 with expected output
    Failure Indicators: ImportError for any package, wrong Python version
    Evidence: .sisyphus/evidence/task-1-uv-project-init.txt

  Scenario: Test fixtures are valid JSON with expected structure
    Tool: Bash
    Preconditions: Fixture files exist in tests/fixtures/
    Steps:
      1. Run: uv run python -c "import json, pathlib; fixtures = list(pathlib.Path('tests/fixtures').glob('*.json')); assert len(fixtures) >= 9, f'Only {len(fixtures)} fixtures'; [json.loads(f.read_text()) for f in fixtures]; print(f'{len(fixtures)} FIXTURES VALID')"
      2. Assert stdout shows "9 FIXTURES VALID" (or more)
      3. Run: uv run python -c "import json; d=json.load(open('tests/fixtures/onpe-api-participantes-presidencial.json')); assert d['success']==True; assert len(d['data'])>=30; print(f'{len(d[\"data\"])} CANDIDATES OK')"
      4. Assert stdout shows "36 CANDIDATES OK" (or similar count)
    Expected Result: All fixtures parse as valid JSON with expected structure
    Failure Indicators: JSONDecodeError, assertion failures, missing files
    Evidence: .sisyphus/evidence/task-1-fixtures-valid.txt

  Scenario: Project structure is correct
    Tool: Bash
    Preconditions: uv init completed
    Steps:
      1. Run: ls -la pyproject.toml .python-version .gitignore src/resultadosonpe/__init__.py src/resultadosonpe/__main__.py tests/__init__.py tests/conftest.py
      2. Assert all files exist (exit 0)
      3. Run: cat pyproject.toml | grep -c "urllib3\|textual\|plotext\|pytest\|pytest-bdd"
      4. Assert count >= 5 (all dependencies present)
    Expected Result: All project files exist, pyproject.toml has all deps
    Failure Indicators: Missing files, missing dependencies
    Evidence: .sisyphus/evidence/task-1-project-structure.txt
  ```

  **Evidence to Capture:**
  - [ ] task-1-uv-project-init.txt
  - [ ] task-1-fixtures-valid.txt
  - [ ] task-1-project-structure.txt

  **Commit**: YES
  - Message: `chore(project): scaffold uv project with deps and fixtures`
  - Files: `pyproject.toml, .gitignore, .python-version, uv.lock, src/resultadosonpe/__init__.py, src/resultadosonpe/__main__.py, tests/__init__.py, tests/conftest.py, tests/fixtures/*.json`
  - Pre-commit: `uv run python -c "import textual; import urllib3; print('OK')"`

- [ ] 2. Data Models with TDD Tests

  **What to do**:
  - **RED**: Write failing tests FIRST in `tests/test_models.py` for all data models:
    - `TestProcesoElectoral`: Parse `onpe-api-proceso-activo.json` fixture → assert `id=2`, `nombre`, `idEleccionPrincipal=10`, `tipoProcesoElectoral="bicameralidad"`
    - `TestEleccion`: Parse `onpe-api-elecciones.json` fixture → assert list of elections, find by id, verify `idEleccion`, `nombre`, `url`, `esPrincipal` fields
    - `TestTotales`: Parse `onpe-api-totales-presidencial.json` fixture → assert `actasContabilizadas=0.022`, `contabilizadas=20`, `totalActas=92766`, `totalVotosEmitidos`, `totalVotosValidos`, `fechaActualizacion` (converted from epoch ms to datetime)
    - `TestParticipantePresidencial`: Parse single entry from `onpe-api-participantes-presidencial.json` → assert `nombreAgrupacionPolitica`, `nombreCandidato`, `totalVotosValidos`, `porcentajeVotosValidos`, `porcentajeVotosEmitidos`
    - `TestParticipanteCongresional`: Parse single entry from `onpe-api-participantes-senadores.json` → assert party-level fields (no `nombreCandidato`), verify optional field handling
    - `TestResultadoEleccion`: Composite model holding `Totales` + list of `Participante` for a given election
    - Test edge cases: empty data list `[]`, `success=false`, missing optional fields
  - **GREEN**: Implement in `src/resultadosonpe/models.py`:
    - Use Python `dataclasses` with `@dataclass` (or plain classes with `__init__`)
    - `ProcesoElectoral`, `Eleccion`, `Totales`, `Participante`, `ResultadoEleccion` dataclasses
    - Factory classmethods: `Totales.from_dict(data)`, `Participante.from_dict(data)`, etc.
    - `fechaActualizacion` conversion: epoch_ms / 1000 → `datetime.fromtimestamp()`
    - Handle `nombreCandidato` as `Optional[str]` (present for Presidential, absent for Congressional)
  - **REFACTOR**: Clean up any duplication, ensure type hints are complete

  **Must NOT do**:
  - Do NOT use Pydantic or attrs — use stdlib `dataclasses` to keep deps minimal
  - Do NOT hit the live API — use only fixture files
  - Do NOT add validation beyond basic type conversion — no JSON Schema, no cerberus

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: TDD requires careful RED-GREEN-REFACTOR discipline and multiple test scenarios
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 3)
  - **Blocks**: Tasks 4, 5, 6, 7
  - **Blocked By**: None (can start immediately — fixtures can be loaded from the existing JSON files in project root, or created inline in tests if Task 1 hasn't completed yet)

  **References**:

  **API/Type References** (exact JSON shapes to model):
  - Presidential participante: `{"nombreAgrupacionPolitica": str, "codigoAgrupacionPolitica": int, "nombreCandidato": str, "dniCandidato": str, "totalVotosValidos": int, "porcentajeVotosValidos": float, "porcentajeVotosEmitidos": float}`
  - Congressional participante: `{"nombreAgrupacionPolitica": str, "codigoAgrupacionPolitica": int, "totalVotosValidos": int, "porcentajeVotosValidos": float, "porcentajeVotosEmitidos": float}` (NO nombreCandidato)
  - Totales: `{"actasContabilizadas": float, "contabilizadas": int, "totalActas": int, "participacionCiudadana": float, "fechaActualizacion": int(epoch_ms), "totalVotosEmitidos": int, "totalVotosValidos": int}`
  - Proceso: `{"id": int, "nombre": str, "acronimo": str, "fechaProceso": int(epoch_ms), "idEleccionPrincipal": int, "tipoProcesoElectoral": str, "activoFechaProceso": bool}`
  - Eleccion: `{"id": int, "nombre": str, "padre": int, "hijos": bool, "icono": str, "orden": int, "idEleccion": int, "url": str, "esPrincipal": bool, "descripcion": str}`

  **Test References**:
  - Fixture files in `tests/fixtures/` (or project root if Task 1 hasn't run yet): all `onpe-api-*.json` files

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: All model tests pass (TDD GREEN)
    Tool: Bash
    Preconditions: src/resultadosonpe/models.py exists, tests/test_models.py exists
    Steps:
      1. Run: uv run pytest tests/test_models.py -v
      2. Assert exit code 0
      3. Assert output contains "passed" and "0 failed" (or no "FAILED" lines)
      4. Assert test count >= 10 (at least: proceso, eleccion, totales, participante_pres, participante_cong, resultado, empty_data, success_false, missing_fields, timestamp_conversion)
    Expected Result: All tests pass, covering all model classes and edge cases
    Failure Indicators: Any "FAILED" in output, exit code != 0
    Evidence: .sisyphus/evidence/task-2-model-tests.txt

  Scenario: Models parse real fixture data correctly
    Tool: Bash
    Preconditions: Fixture files available
    Steps:
      1. Run: uv run python -c "
         from resultadosonpe.models import Participante, Totales
         import json
         data = json.load(open('tests/fixtures/onpe-api-participantes-presidencial.json'))
         participants = [Participante.from_dict(d) for d in data['data']]
         assert len(participants) == 36, f'Expected 36, got {len(participants)}'
         top = max(participants, key=lambda p: p.total_votos_validos)
         assert top.nombre_candidato is not None, 'Presidential should have candidate name'
         print(f'TOP: {top.nombre_candidato} ({top.porcentaje_votos_validos}%)')
         totales_data = json.load(open('tests/fixtures/onpe-api-totales-presidencial.json'))
         t = Totales.from_dict(totales_data['data'])
         assert t.total_actas == 92766
         assert t.fecha_actualizacion is not None
         print(f'ACTAS: {t.contabilizadas}/{t.total_actas} ({t.actas_contabilizadas}%)')
         print('ALL MODELS OK')
         "
      2. Assert stdout contains "ALL MODELS OK"
    Expected Result: Models parse all fixture data without errors
    Failure Indicators: KeyError, TypeError, assertion failures
    Evidence: .sisyphus/evidence/task-2-models-parse-fixtures.txt

  Scenario: Edge case - empty data and error responses
    Tool: Bash
    Preconditions: models.py handles edge cases
    Steps:
      1. Run: uv run python -c "
         from resultadosonpe.models import Participante, Totales
         empty = {'success': True, 'data': []}
         result = [Participante.from_dict(d) for d in empty['data']]
         assert result == [], 'Empty data should return empty list'
         print('EMPTY DATA OK')
         "
      2. Assert stdout contains "EMPTY DATA OK"
    Expected Result: Empty/error responses handled gracefully
    Evidence: .sisyphus/evidence/task-2-models-edge-cases.txt
  ```

  **Evidence to Capture:**
  - [ ] task-2-model-tests.txt
  - [ ] task-2-models-parse-fixtures.txt
  - [ ] task-2-models-edge-cases.txt

  **Commit**: YES (groups with Task 3)
  - Message: `feat(models): add data models with TDD tests and BDD features`
  - Files: `src/resultadosonpe/models.py, tests/test_models.py`
  - Pre-commit: `uv run pytest tests/test_models.py -v`

- [ ] 3. BDD Feature Files for Business Logic

  **What to do**:
  - Create `features/` directory at project root
  - Create `features/conftest.py` for pytest-bdd configuration
  - Write BDD feature files (Gherkin syntax) for core business logic:
    - `features/api_parsing.feature`:
      ```gherkin
      Feature: ONPE API Response Parsing
        Scenario: Parse presidential election results
          Given the ONPE API returns presidential participantes data
          When the response is parsed into models
          Then there should be 36 candidates
          And each candidate should have a name and party
          And votes should be non-negative numbers

        Scenario: Parse vote counting totals
          Given the ONPE API returns totals for election 10
          When the totals are parsed
          Then the total actas count should be 92766
          And the update timestamp should be a valid datetime

        Scenario: Handle empty API response
          Given the ONPE API returns an empty data list
          When the response is parsed
          Then the result should be an empty list
      ```
    - `features/data_transforms.feature`:
      ```gherkin
      Feature: Data Transformation for Display
        Scenario: Get top 10 candidates sorted by votes
          Given presidential results with 36 candidates
          When top 10 are selected by valid votes
          Then exactly 10 candidates should be returned
          And they should be sorted in descending vote order

        Scenario: Truncate long party names
          Given a party name "PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"
          When the name is truncated for display
          Then it should be at most 25 characters
          And it should end with "…"

        Scenario: Extract candidate surname for presidential display
          Given a presidential candidate named "RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"
          When the display name is generated
          Then it should show the surname(s) appropriately
      ```
    - `features/error_handling.feature`:
      ```gherkin
      Feature: Error Handling
        Scenario: API returns HTTP 204 No Content
          Given the API returns status 204 for an election
          When the response is processed
          Then no participants should be returned
          And no error should be raised

        Scenario: API returns HTTP 500 Server Error
          Given the API returns status 500
          When the response is processed
          Then an appropriate error result should be returned
          And the app should not crash
      ```
  - Note: Step definitions will be implemented in Task 6 (after models and transforms exist)

  **Must NOT do**:
  - Do NOT implement step definitions yet — only feature files in this task
  - Do NOT use `behave` — use `pytest-bdd` (Gherkin feature files are compatible)
  - Do NOT write feature files for TUI interactions — those use Textual's pilot testing

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Writing Gherkin feature files is straightforward text creation
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 2)
  - **Blocks**: Task 6 (step definitions)
  - **Blocked By**: None

  **References**:

  **External References**:
  - pytest-bdd Gherkin syntax: https://pytest-bdd.readthedocs.io/en/stable/
  - Feature file format: `.feature` extension, Gherkin keywords (Feature, Scenario, Given, When, Then, And)

  **WHY Each Reference Matters**:
  - pytest-bdd docs needed for correct Gherkin syntax that pytest-bdd can parse (it's slightly different from behave in some edge cases)

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: Feature files are syntactically valid
    Tool: Bash
    Preconditions: features/ directory with .feature files exists
    Steps:
      1. Run: ls features/*.feature | wc -l
      2. Assert count >= 3 (api_parsing, data_transforms, error_handling)
      3. Run: uv run python -c "
         from pathlib import Path
         features = list(Path('features').glob('*.feature'))
         for f in features:
             content = f.read_text()
             assert 'Feature:' in content, f'{f} missing Feature keyword'
             assert 'Scenario:' in content, f'{f} missing Scenario keyword'
             assert 'Given' in content, f'{f} missing Given keyword'
             assert 'Then' in content, f'{f} missing Then keyword'
         print(f'{len(features)} FEATURE FILES VALID')
         "
      4. Assert stdout contains "3 FEATURE FILES VALID" (or more)
    Expected Result: All feature files exist and contain valid Gherkin structure
    Failure Indicators: Missing files, missing Gherkin keywords
    Evidence: .sisyphus/evidence/task-3-feature-files-valid.txt

  Scenario: Feature files cover all required business scenarios
    Tool: Bash
    Preconditions: Feature files exist
    Steps:
      1. Run: grep -c "Scenario:" features/*.feature | awk -F: '{sum+=$2} END {print sum}'
      2. Assert total scenarios >= 8 (parsing: 3, transforms: 3, errors: 2)
    Expected Result: At least 8 BDD scenarios covering parsing, transforms, and error handling
    Evidence: .sisyphus/evidence/task-3-scenario-count.txt
  ```

  **Evidence to Capture:**
  - [ ] task-3-feature-files-valid.txt
  - [ ] task-3-scenario-count.txt

  **Commit**: YES (groups with Task 2)
  - Message: `feat(models): add data models with TDD tests and BDD features`
  - Files: `features/*.feature, features/conftest.py`
  - Pre-commit: `ls features/*.feature`

- [ ] 4. Data Transforms with TDD Tests

  **What to do**:
  - **RED**: Write failing tests FIRST in `tests/test_transforms.py`:
    - `test_top_n_candidates`: Given list of 36 `Participante` objects, `top_n(participants, n=10)` returns exactly 10, sorted descending by `total_votos_validos`
    - `test_top_n_with_fewer_than_n`: Given list of 5 participants, `top_n(participants, n=10)` returns all 5 sorted descending
    - `test_top_n_empty_list`: Given empty list, returns empty list
    - `test_truncate_party_name`: `truncate_name("PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO", max_len=25)` → `"PRIMERO LA GENTE – COM…"` (24 chars + ellipsis = 25)
    - `test_truncate_short_name`: `truncate_name("FUERZA POPULAR", max_len=25)` → `"FUERZA POPULAR"` (unchanged)
    - `test_extract_surname`: `extract_display_name("RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA")` → `"LÓPEZ ALIAGA"` (last two words, or a reasonable surname extraction)
    - `test_extract_surname_single_word`: Handle edge case of single-word names
    - `test_format_percentage`: `format_percentage(24.707)` → `"24.71%"`
    - `test_format_percentage_zero`: `format_percentage(0.0)` → `"0.00%"`
    - `test_format_timestamp`: `format_timestamp(1776038405499)` → valid datetime string (epoch ms → human-readable)
    - `test_prepare_chart_data_presidential`: Given `ResultadoEleccion` with presidential data, returns `(names: list[str], values: list[float])` tuple ready for `plt.bar()` — names are candidate surnames, values are `porcentajeVotosValidos`, top 10, sorted descending
    - `test_prepare_chart_data_congressional`: Same but names are truncated party names (no candidate names in congressional)
  - **GREEN**: Implement in `src/resultadosonpe/transforms.py`:
    - `top_n(participants: list[Participante], n: int = 10) -> list[Participante]` — sort descending by `total_votos_validos`, take first N
    - `truncate_name(name: str, max_len: int = 25) -> str` — truncate with "…" if exceeds max_len
    - `extract_display_name(full_name: str) -> str` — extract surname(s) for presidential display
    - `format_percentage(value: float) -> str` — format to 2 decimal places with % suffix
    - `format_timestamp(epoch_ms: int) -> str` — convert epoch milliseconds to human-readable local time string
    - `prepare_chart_data(resultado: ResultadoEleccion, n: int = 10, use_candidate_names: bool = False) -> tuple[list[str], list[float]]` — main function that combines top_n + name formatting, returns (names, percentages) for plotext
  - **REFACTOR**: Ensure all functions are pure (no side effects), well-typed

  **Must NOT do**:
  - Do NOT add locale/i18n support — use simple string operations
  - Do NOT create complex name parsing with NLP — simple last-word extraction is sufficient
  - Do NOT import any additional libraries — stdlib only for transforms

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: TDD discipline with multiple test scenarios, pure function design requires careful thought
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 5, once Task 2 is done)
  - **Parallel Group**: Wave 2 (with Tasks 5, 6)
  - **Blocks**: Tasks 6, 7
  - **Blocked By**: Task 2 (needs models for Participante, Totales, ResultadoEleccion types)

  **References**:

  **API/Type References**:
  - `src/resultadosonpe/models.py` — Import `Participante`, `Totales`, `ResultadoEleccion` from here
  - Presidential candidate names: `"RAFAEL BERNARDO LÓPEZ ALIAGA CAZORLA"`, `"KEIKO SOFIA FUJIMORI HIGUCHI"`, `"JORGE NIETO MONTESINOS"` — use these as test data for surname extraction
  - Long party names: `"PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO"` (60 chars), `"AVANZA PAÍS - PARTIDO DE INTEGRACIÓN SOCIAL"` (44 chars), `"PARTIDO DE LOS TRABAJADORES Y EMPRENDEDORES PTE - PERÚ"` (55 chars)

  **Test References**:
  - `tests/fixtures/onpe-api-participantes-presidencial.json` — Real data with 36 candidates for integration testing of prepare_chart_data
  - `tests/fixtures/onpe-api-participantes-senadores.json` — Real data for congressional (party-only) chart data

  **WHY Each Reference Matters**:
  - Models module provides the types that transforms operate on — must import and use them
  - Real fixture data tests the full pipeline from JSON → Model → Transform → chart-ready tuple

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: All transform tests pass (TDD GREEN)
    Tool: Bash
    Preconditions: src/resultadosonpe/transforms.py and tests/test_transforms.py exist
    Steps:
      1. Run: uv run pytest tests/test_transforms.py -v
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
      4. Assert test count >= 12
    Expected Result: All transform tests pass
    Failure Indicators: Any "FAILED" in output
    Evidence: .sisyphus/evidence/task-4-transform-tests.txt

  Scenario: Top 10 extraction works on real fixture data
    Tool: Bash
    Preconditions: Fixture files and models available
    Steps:
      1. Run: uv run python -c "
         import json
         from resultadosonpe.models import Participante
         from resultadosonpe.transforms import top_n, prepare_chart_data, truncate_name
         data = json.load(open('tests/fixtures/onpe-api-participantes-presidencial.json'))
         participants = [Participante.from_dict(d) for d in data['data']]
         top = top_n(participants, 10)
         assert len(top) == 10, f'Expected 10, got {len(top)}'
         assert top[0].total_votos_validos >= top[1].total_votos_validos, 'Not sorted descending'
         assert top[0].total_votos_validos >= top[-1].total_votos_validos, 'Not sorted descending'
         print(f'TOP 10 OK: {top[0].nombre_candidato} leads with {top[0].porcentaje_votos_validos}%')
         long_name = 'PRIMERO LA GENTE – COMUNIDAD, ECOLOGÍA, LIBERTAD Y PROGRESO'
         truncated = truncate_name(long_name, 25)
         assert len(truncated) <= 25, f'Truncated name too long: {len(truncated)}'
         print(f'TRUNCATE OK: {truncated}')
         print('ALL TRANSFORMS OK')
         "
      2. Assert stdout contains "ALL TRANSFORMS OK"
    Expected Result: Transforms work correctly on real fixture data
    Evidence: .sisyphus/evidence/task-4-transforms-real-data.txt
  ```

  **Evidence to Capture:**
  - [ ] task-4-transform-tests.txt
  - [ ] task-4-transforms-real-data.txt

  **Commit**: YES (groups with Task 5)
  - Message: `feat(core): add API client and data transforms with TDD`
  - Files: `src/resultadosonpe/transforms.py, tests/test_transforms.py`
  - Pre-commit: `uv run pytest tests/test_transforms.py -v`

- [ ] 5. API Client with TDD Tests

  **What to do**:
  - **RED**: Write failing tests FIRST in `tests/test_api_client.py`:
    - Use `unittest.mock.patch` to mock `urllib3.PoolManager.request` — NEVER hit the live API in tests
    - `test_get_proceso_activo`: Mock returns fixture JSON for proceso endpoint → assert returns `ProcesoElectoral` with `id=2`
    - `test_get_elecciones`: Mock returns fixture JSON → assert returns list of `Eleccion` objects, including one with `idEleccion=10, esPrincipal=True`
    - `test_get_totales`: Mock returns fixture JSON → assert returns `Totales` with correct `totalActas`, `contabilizadas`, `fechaActualizacion` as datetime
    - `test_get_participantes_presidential`: Mock returns fixture JSON → assert returns list of 36 `Participante` objects with `nombreCandidato` populated
    - `test_get_participantes_congressional`: Mock returns fixture JSON for senadores → assert returns list of `Participante` objects WITHOUT `nombreCandidato`
    - `test_get_participantes_204`: Mock returns HTTP 204 (no content) → assert returns empty list, no exception
    - `test_get_participantes_500`: Mock returns HTTP 500 → assert raises or returns error result (define error handling pattern)
    - `test_get_participantes_timeout`: Mock raises `urllib3.exceptions.TimeoutError` → assert graceful handling
    - `test_get_participantes_connection_error`: Mock raises `urllib3.exceptions.ConnectionError` → assert graceful handling
    - `test_headers_are_set`: Verify that all requests include `Accept: application/json`, `Referer`, and `User-Agent` headers
    - `test_base_url_configurable`: Create client with custom base URL → assert requests go to custom URL (for testability)
  - **GREEN**: Implement in `src/resultadosonpe/api_client.py`:
    - `ONPEClient` class:
      - `__init__(self, base_url: str = "https://resultadoelectoral.onpe.gob.pe/presentacion-backend")` — creates `urllib3.PoolManager()`, stores headers
      - `_headers` property returning `{"Accept": "application/json", "Referer": "https://resultadoelectoral.onpe.gob.pe/", "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}`
      - `_get(self, path: str) -> dict | None` — internal method that does `self.pool.request("GET", url, headers=self._headers)`, handles status codes (200 → parse JSON, 204 → return None, 4xx/5xx → raise or return error)
      - `get_proceso_activo(self) -> ProcesoElectoral`
      - `get_elecciones(self, proceso_id: int) -> list[Eleccion]`
      - `get_totales(self, election_id: int) -> Totales`
      - `get_participantes(self, election_id: int) -> list[Participante]`
    - Error handling: Catch `urllib3.exceptions.HTTPError`, `TimeoutError`, `ConnectionError` → return typed error or raise custom `ONPEAPIError`
  - **REFACTOR**: Extract common patterns, ensure type annotations are complete

  **Must NOT do**:
  - Do NOT hit the live ONPE API in any test — mock ALL HTTP calls
  - Do NOT use `requests`, `httpx`, or `aiohttp` — urllib3 only as per user requirement
  - Do NOT add retry logic in this task — that comes in Task 9 (error handling)
  - Do NOT add caching — keep it simple, each call hits the API

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: API client with comprehensive mocking, error handling patterns, and TDD requires deep focus
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 4, once Tasks 1 and 2 are done)
  - **Parallel Group**: Wave 2 (with Tasks 4, 6)
  - **Blocks**: Tasks 6, 8
  - **Blocked By**: Tasks 1 (needs uv project with urllib3 installed), 2 (needs model types)

  **References**:

  **Pattern References**:
  - `src/resultadosonpe/models.py` — Import all model types from here for return types

  **API References** (exact endpoints the client wraps):
  - `GET /proceso/proceso-electoral-activo` → `{"success": true, "data": {"id": 2, ...}}`
  - `GET /proceso/{processId}/elecciones` → `{"success": true, "data": [{"id": 31, "idEleccion": 10, ...}, ...]}`
  - `GET /resumen-general/totales?idEleccion={id}&tipoFiltro=eleccion` → `{"success": true, "data": {"actasContabilizadas": 0.022, ...}}`
  - `GET /resumen-general/participantes?idEleccion={id}&tipoFiltro=eleccion` → `{"success": true, "data": [{candidate/party}, ...]}`
  - Headers REQUIRED: `Accept: application/json`, `Referer: https://resultadoelectoral.onpe.gob.pe/`, `User-Agent: Mozilla/5.0...`
  - HTTP 204 = no data for that election at national level (elections 13, 14)

  **Test References**:
  - `tests/fixtures/onpe-api-proceso-activo.json` — Mock response for proceso endpoint
  - `tests/fixtures/onpe-api-elecciones.json` — Mock response for elecciones endpoint
  - `tests/fixtures/onpe-api-totales-presidencial.json` — Mock response for totales
  - `tests/fixtures/onpe-api-participantes-presidencial.json` — Mock response for presidential participantes
  - `tests/fixtures/onpe-api-participantes-senadores.json` — Mock response for congressional participantes

  **External References**:
  - urllib3 PoolManager: `http = urllib3.PoolManager(); resp = http.request("GET", url, headers={...}); resp.status; resp.data`
  - urllib3 exceptions: `urllib3.exceptions.HTTPError`, `urllib3.exceptions.TimeoutError`, `urllib3.exceptions.MaxRetryError`

  **WHY Each Reference Matters**:
  - Fixture files provide exact mock responses — load them in tests and patch `PoolManager.request` to return `MockResponse(data=fixture_bytes, status=200)`
  - The exact headers are CRITICAL — without them the ONPE backend returns HTML instead of JSON

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: All API client tests pass (TDD GREEN)
    Tool: Bash
    Preconditions: src/resultadosonpe/api_client.py and tests/test_api_client.py exist
    Steps:
      1. Run: uv run pytest tests/test_api_client.py -v
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
      4. Assert test count >= 11 (proceso, elecciones, totales, participantes_pres, participantes_cong, 204, 500, timeout, connection_error, headers, base_url)
    Expected Result: All API client tests pass with mocked HTTP
    Failure Indicators: Any "FAILED", import errors
    Evidence: .sisyphus/evidence/task-5-api-client-tests.txt

  Scenario: API client can reach live ONPE endpoint (smoke test)
    Tool: Bash
    Preconditions: Network access available
    Steps:
      1. Run: uv run python -c "
         from resultadosonpe.api_client import ONPEClient
         client = ONPEClient()
         proceso = client.get_proceso_activo()
         assert proceso.id == 2, f'Unexpected proceso id: {proceso.id}'
         print(f'PROCESO: {proceso.nombre}')
         participantes = client.get_participantes(10)
         assert len(participantes) > 0, 'No presidential candidates returned'
         print(f'PRESIDENCIAL: {len(participantes)} candidates')
         print('LIVE API SMOKE TEST OK')
         "
      2. Assert stdout contains "LIVE API SMOKE TEST OK"
    Expected Result: Client successfully fetches live data from ONPE
    Failure Indicators: Connection errors, JSON parse errors, assertion failures
    Evidence: .sisyphus/evidence/task-5-api-client-live-smoke.txt

  Scenario: API client handles errors gracefully
    Tool: Bash
    Preconditions: API client with error handling
    Steps:
      1. Run: uv run python -c "
         from resultadosonpe.api_client import ONPEClient
         client = ONPEClient()
         result = client.get_participantes(13)  # Diputados returns 204
         assert result == [] or result is None, f'Expected empty for 204, got: {result}'
         print('204 HANDLING OK')
         print('ERROR HANDLING OK')
         "
      2. Assert stdout contains "ERROR HANDLING OK"
    Expected Result: 204 responses return empty result without crashing
    Evidence: .sisyphus/evidence/task-5-api-client-error-handling.txt
  ```

  **Evidence to Capture:**
  - [ ] task-5-api-client-tests.txt
  - [ ] task-5-api-client-live-smoke.txt
  - [ ] task-5-api-client-error-handling.txt

  **Commit**: YES (groups with Task 4)
  - Message: `feat(core): add API client and data transforms with TDD`
  - Files: `src/resultadosonpe/api_client.py, tests/test_api_client.py`
  - Pre-commit: `uv run pytest tests/test_api_client.py -v`

- [ ] 6. BDD Step Definitions

  **What to do**:
  - Implement pytest-bdd step definitions for ALL scenarios in the feature files created in Task 3
  - Create `features/steps/` directory (or implement directly in `features/` test files — pytest-bdd supports both patterns)
  - For pytest-bdd, each feature file gets a corresponding test file: `features/test_api_parsing.py`, `features/test_data_transforms.py`, `features/test_error_handling.py`
  - Each test file uses `@scenario` or `scenarios()` decorator to bind to the `.feature` file
  - Step definitions use `@given`, `@when`, `@then` decorators from `pytest_bdd`
  - Steps for `api_parsing.feature`:
    - `@given("the ONPE API returns presidential participantes data")` → load `tests/fixtures/onpe-api-participantes-presidencial.json`
    - `@when("the response is parsed into models")` → call `Participante.from_dict()` on each entry
    - `@then("there should be 36 candidates")` → assert `len(participants) == 36`
    - etc.
  - Steps for `data_transforms.feature`:
    - `@given("presidential results with 36 candidates")` → load fixture, parse into models
    - `@when("top 10 are selected by valid votes")` → call `top_n(participants, 10)`
    - `@then("exactly 10 candidates should be returned")` → assert length
    - Name truncation and surname extraction steps
  - Steps for `error_handling.feature`:
    - `@given("the API returns status 204 for an election")` → mock urllib3 response with status 204
    - `@when("the response is processed")` → call `client.get_participantes()`
    - `@then("no participants should be returned")` → assert empty list
  - Use `conftest.py` in features/ for shared fixtures (loaded JSON data, mock client)

  **Must NOT do**:
  - Do NOT use `behave` — use `pytest-bdd` exclusively
  - Do NOT modify the feature files from Task 3 (only add step implementations)
  - Do NOT test TUI interactions via BDD — those use Textual's pilot

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Requires understanding of pytest-bdd patterns and connecting Gherkin steps to actual code
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO (sequential — needs Tasks 2, 3, 4, 5 complete)
  - **Parallel Group**: Wave 2 (starts after Tasks 4 and 5 complete)
  - **Blocks**: Task 10 (integration)
  - **Blocked By**: Tasks 2 (models), 3 (feature files), 4 (transforms), 5 (API client)

  **References**:

  **Pattern References**:
  - `features/api_parsing.feature` — Feature file with Gherkin scenarios to implement
  - `features/data_transforms.feature` — Feature file for transform scenarios
  - `features/error_handling.feature` — Feature file for error scenarios
  - `src/resultadosonpe/models.py` — Import models for parsing steps
  - `src/resultadosonpe/transforms.py` — Import transforms for data transformation steps
  - `src/resultadosonpe/api_client.py` — Import client for error handling steps

  **Test References**:
  - `tests/fixtures/*.json` — Fixture data loaded in `@given` steps

  **External References**:
  - pytest-bdd docs: https://pytest-bdd.readthedocs.io/en/stable/ — `@scenario`, `@given`, `@when`, `@then`, `parsers`, `scenarios()` function
  - pytest-bdd requires each test function to use `@scenario("path/to/feature", "Scenario Name")` or `scenarios("path/to/feature")` at module level

  **WHY Each Reference Matters**:
  - Feature files define WHAT to test — step definitions define HOW
  - Models/transforms/client are the actual code being exercised by the BDD steps

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: All BDD scenarios pass
    Tool: Bash
    Preconditions: Feature files and step definitions exist
    Steps:
      1. Run: uv run pytest features/ -v
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
      4. Assert total passed >= 8 (matching minimum scenario count from Task 3)
    Expected Result: All BDD scenarios pass via pytest-bdd
    Failure Indicators: Step not found errors, assertion failures, import errors
    Evidence: .sisyphus/evidence/task-6-bdd-all-pass.txt

  Scenario: No unimplemented steps remain
    Tool: Bash
    Preconditions: Step definitions cover all scenarios
    Steps:
      1. Run: uv run pytest features/ -v 2>&1 | grep -i "not found\|missing\|undefined\|no match"
      2. Assert output is empty (no missing step definitions)
    Expected Result: Every Gherkin step has a matching Python step definition
    Failure Indicators: "step not found", "missing step definition" in output
    Evidence: .sisyphus/evidence/task-6-bdd-no-missing-steps.txt
  ```

  **Evidence to Capture:**
  - [ ] task-6-bdd-all-pass.txt
  - [ ] task-6-bdd-no-missing-steps.txt

  **Commit**: YES
  - Message: `test(bdd): implement BDD step definitions for all feature scenarios`
  - Files: `features/test_api_parsing.py, features/test_data_transforms.py, features/test_error_handling.py, features/conftest.py`
  - Pre-commit: `uv run pytest features/ -v`

- [ ] 7. Election Bar Chart Widget

  **What to do**:
  - Create `src/resultadosonpe/widgets.py` with a reusable `ElectionChart` widget that wraps `PlotextPlot`
  - `ElectionChart(PlotextPlot)` subclass:
    - Constructor accepts: `title: str`, `election_id: int`, `use_candidate_names: bool = False`
    - `update_data(self, names: list[str], values: list[float], progress: float)` method:
      1. `self.plt.clear_data()`
      2. `self.plt.title(self.chart_title)`
      3. `self.plt.bar(names, values, orientation="h")` — horizontal bars for readability with long names
      4. `self.refresh()`
    - Handle empty data gracefully: if names/values are empty, show "Esperando datos..." text via `plt.text()`  or clear the plot
  - Create `src/resultadosonpe/widgets.py` also with:
    - `ProgressHeader(Static)` widget: displays process name, actas progress (X/Y = Z%), and last update time
    - `update_progress(self, proceso_nombre: str, actas_pct: float, contabilizadas: int, total_actas: int, last_update: str)` method
  - Write Textual pilot tests in `tests/test_app.py` (or `tests/test_widgets.py`):
    - Test that `ElectionChart` mounts without errors
    - Test that `update_data()` with valid data doesn't crash
    - Test that `update_data()` with empty data doesn't crash
    - Test that `ProgressHeader` displays correct text after `update_progress()`
    - Use `async with app.run_test() as pilot:` pattern from Textual's testing framework

  **Must NOT do**:
  - Do NOT use `self.app.refresh()` — use `self.refresh()` on the specific widget
  - Do NOT use vertical bars — use horizontal (`orientation="h"`) for readability with long names
  - Do NOT show more than 10 entries per chart — the transform layer handles top-N selection
  - Do NOT add click/mouse interactions — keyboard only

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: TUI widget design and layout is a visual/UI concern
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 8 partially, but 8 depends on 7)
  - **Parallel Group**: Wave 3 (first task in wave)
  - **Blocks**: Task 8
  - **Blocked By**: Tasks 2 (models for type hints), 4 (transforms for data prep)

  **References**:

  **Pattern References**:
  - `src/resultadosonpe/transforms.py:prepare_chart_data()` — Returns `(names, values)` tuple that feeds into `update_data()`
  - `src/resultadosonpe/models.py:Totales` — Provides `actas_contabilizadas`, `contabilizadas`, `total_actas`, `fecha_actualizacion` for progress display

  **External References**:
  - textual-plotext streaming data pattern:
    ```python
    class StreamingDataPlot(PlotextPlot):
        def update_data(self, names, values):
            self.plt.clear_data()
            self.plt.bar(names, values, orientation="h")
            self.refresh()
    ```
  - Textual pilot testing:
    ```python
    async def test_widget():
        app = MyApp()
        async with app.run_test() as pilot:
            chart = app.query_one(ElectionChart)
            chart.update_data(["A", "B"], [10.0, 20.0], 50.0)
            assert chart is not None
    ```
  - textual-plotext `plt.clear_data()` is REQUIRED before redrawing — omitting it causes ghost data from previous render
  - `batch_update()` context manager — use when refreshing multiple charts simultaneously to avoid flicker

  **WHY Each Reference Matters**:
  - `prepare_chart_data()` is the bridge between API data and chart widget — widget expects (names, values) tuples
  - `clear_data()` gotcha is the #1 bug source with textual-plotext streaming updates

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: Widget tests pass
    Tool: Bash
    Preconditions: src/resultadosonpe/widgets.py and widget tests exist
    Steps:
      1. Run: uv run pytest tests/test_widgets.py -v (or tests/test_app.py if widgets tested there)
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
      4. Assert test count >= 4 (mount, update_data, empty_data, progress_header)
    Expected Result: All widget tests pass using Textual's async pilot
    Failure Indicators: Import errors, Textual runtime errors
    Evidence: .sisyphus/evidence/task-7-widget-tests.txt

  Scenario: Widget renders chart with fixture data
    Tool: Bash
    Preconditions: Widgets and transforms available
    Steps:
      1. Run: uv run python -c "
         import json
         from resultadosonpe.models import Participante
         from resultadosonpe.transforms import prepare_chart_data, top_n
         from resultadosonpe.widgets import ElectionChart
         data = json.load(open('tests/fixtures/onpe-api-participantes-presidencial.json'))
         participants = [Participante.from_dict(d) for d in data['data']]
         names, values = prepare_chart_data(participants, n=10, use_candidate_names=True)
         assert len(names) == 10, f'Expected 10 names, got {len(names)}'
         assert len(values) == 10, f'Expected 10 values, got {len(values)}'
         assert all(len(n) <= 25 for n in names), 'Names should be truncated'
         print(f'CHART DATA: {list(zip(names, values))[:3]}...')
         print('WIDGET DATA PREP OK')
         "
      2. Assert stdout contains "WIDGET DATA PREP OK"
    Expected Result: Chart data preparation works correctly for widget consumption
    Evidence: .sisyphus/evidence/task-7-widget-data-prep.txt
  ```

  **Evidence to Capture:**
  - [ ] task-7-widget-tests.txt
  - [ ] task-7-widget-data-prep.txt

  **Commit**: YES (groups with Task 8)
  - Message: `feat(tui): add election chart widget and main app`
  - Files: `src/resultadosonpe/widgets.py, tests/test_widgets.py`
  - Pre-commit: `uv run pytest tests/test_widgets.py -v`

- [ ] 8. Main TUI App with Auto-Refresh

  **What to do**:
  - Implement `src/resultadosonpe/app.py` — the main Textual `App` subclass `ElectionApp`:
    - `compose()` method yields layout:
      1. `Header()` (Textual built-in) with app title "ONPE Resultados Electorales 2026"
      2. `ProgressHeader()` custom widget (from widgets.py) showing actas progress
      3. `VerticalScroll()` container with 3 `ElectionChart` widgets:
         - Presidential (election_id=10, use_candidate_names=True)
         - Senadores distrito único (election_id=15, use_candidate_names=False)
         - Parlamento Andino (election_id=12, use_candidate_names=False)
      4. `Footer()` (Textual built-in) showing key bindings
    - `on_mount()`:
      1. Create `ONPEClient()` instance
      2. Call `self.refresh_data()` immediately for initial load
      3. Call `self.set_interval(30, self.refresh_data)` for auto-refresh
    - `refresh_data()` method — MUST use `@work(thread=True)` decorator or `self.run_worker()`:
      1. In worker thread: fetch totales and participantes for elections 10, 15, 12 using `ONPEClient`
      2. Back on main thread (via `self.call_from_thread()` or worker callback): update each `ElectionChart` widget with new data
      3. Update `ProgressHeader` with actas progress
      4. Use `self.app.batch_update()` context manager when updating all 3 charts + header simultaneously
    - Key bindings:
      - `q` → `self.exit()` (quit)
      - `r` → `self.refresh_data()` (force refresh)
    - `__main__.py` updated: `from resultadosonpe.app import ElectionApp; ElectionApp().run()`
  - Handle all error states in the worker:
    - API timeout/connection error → show "Error de conexión" in ProgressHeader, keep previous chart data
    - API returns unexpected data → log warning, keep previous chart data
    - First load fails → show "Conectando..." state in charts

  **Must NOT do**:
  - Do NOT call urllib3 directly in the main Textual thread — MUST use `@work(thread=True)` or `run_worker()`
  - Do NOT use `self.app.refresh()` to update charts — use individual `widget.refresh()` calls
  - Do NOT fetch district-level data (elections 13, 14) — only national aggregates
  - Do NOT add configuration files or CLI args beyond `--help`
  - Do NOT add any CSS file — use inline styles or Textual defaults

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: Integrating async workers, multiple widgets, real-time updates, and error handling requires careful orchestration
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (after Task 7)
  - **Blocks**: Tasks 9, 10
  - **Blocked By**: Tasks 5 (API client), 7 (chart widget)

  **References**:

  **Pattern References**:
  - `src/resultadosonpe/api_client.py:ONPEClient` — Used to fetch live data in worker thread
  - `src/resultadosonpe/transforms.py:prepare_chart_data()` — Transforms API data to chart-ready format
  - `src/resultadosonpe/widgets.py:ElectionChart` — Chart widgets to update
  - `src/resultadosonpe/widgets.py:ProgressHeader` — Progress display widget to update
  - `src/resultadosonpe/models.py` — All types for data flow

  **External References**:
  - Textual `@work(thread=True)` pattern for non-blocking I/O:
    ```python
    @work(thread=True)
    async def refresh_data(self) -> None:
        client = ONPEClient()
        totales = client.get_totales(10)
        participantes = client.get_participantes(10)
        self.call_from_thread(self._update_charts, totales, participantes)
    ```
  - Textual `batch_update()` for flicker-free multi-widget update:
    ```python
    with self.batch_update():
        chart1.update_data(names1, values1, progress)
        chart2.update_data(names2, values2, progress)
        header.update_progress(...)
    ```
  - Textual `set_interval(30, self.refresh_data)` for periodic polling
  - Textual key bindings: `BINDINGS = [Binding("q", "quit", "Quit"), Binding("r", "refresh", "Refresh")]`

  **WHY Each Reference Matters**:
  - `@work(thread=True)` is CRITICAL — without it, urllib3 blocks the entire TUI event loop for each API call
  - `batch_update()` prevents visual flicker when updating 3 charts + header simultaneously
  - `set_interval()` drives the auto-refresh loop

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: App launches and renders initial state
    Tool: interactive_bash (tmux)
    Preconditions: All modules implemented
    Steps:
      1. Create tmux session: new-session -d -s onpe-test
      2. Send: send-keys -t onpe-test "uv run python -m resultadosonpe" Enter
      3. Wait 10 seconds for initial data load
      4. Capture: send-keys -t onpe-test "" && capture-pane -t onpe-test -p > .sisyphus/evidence/task-8-app-launch.txt
      5. Assert captured output contains "ONPE" or "Resultados" or "Presidencial"
      6. Assert captured output contains "%" (actas progress)
      7. Send quit: send-keys -t onpe-test "q"
    Expected Result: App launches, shows election data, responds to quit
    Failure Indicators: Traceback in output, blank screen, hang
    Evidence: .sisyphus/evidence/task-8-app-launch.txt

  Scenario: App module imports correctly
    Tool: Bash
    Preconditions: app.py and __main__.py exist
    Steps:
      1. Run: uv run python -c "from resultadosonpe.app import ElectionApp; print('IMPORT OK')"
      2. Assert stdout contains "IMPORT OK"
      3. Run: uv run python -c "
         from resultadosonpe.app import ElectionApp
         app = ElectionApp()
         assert hasattr(app, 'refresh_data'), 'Missing refresh_data method'
         assert hasattr(app, 'BINDINGS'), 'Missing BINDINGS'
         print('APP STRUCTURE OK')
         "
      4. Assert stdout contains "APP STRUCTURE OK"
    Expected Result: App class imports and has required methods
    Evidence: .sisyphus/evidence/task-8-app-import.txt

  Scenario: Force refresh with 'r' key works
    Tool: interactive_bash (tmux)
    Preconditions: App running in tmux
    Steps:
      1. Create tmux session: new-session -d -s onpe-refresh
      2. Send: send-keys -t onpe-refresh "uv run python -m resultadosonpe" Enter
      3. Wait 5 seconds for initial load
      4. Send r key: send-keys -t onpe-refresh "r"
      5. Wait 5 seconds for refresh
      6. Capture: capture-pane -t onpe-refresh -p > .sisyphus/evidence/task-8-force-refresh.txt
      7. Assert no traceback in captured output
      8. Send quit: send-keys -t onpe-refresh "q"
    Expected Result: Pressing 'r' triggers data refresh without crash
    Evidence: .sisyphus/evidence/task-8-force-refresh.txt
  ```

  **Evidence to Capture:**
  - [ ] task-8-app-launch.txt
  - [ ] task-8-app-import.txt
  - [ ] task-8-force-refresh.txt

  **Commit**: YES (groups with Task 7)
  - Message: `feat(tui): add election chart widget and main app`
  - Files: `src/resultadosonpe/app.py, src/resultadosonpe/__main__.py, tests/test_app.py`
  - Pre-commit: `uv run pytest tests/ -v`

- [ ] 9. Error Handling, Edge Cases, and Polish

  **What to do**:
  - Add robust error handling throughout the app:
    - **API client**: Add retry with exponential backoff (max 3 retries, 1s/2s/4s delays) using urllib3's built-in `Retry` object: `Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])`
    - **TUI stale data indicator**: When API call fails, update `ProgressHeader` to show "⚠ Datos desactualizados (última actualización: HH:MM:SS)" in yellow/orange
    - **TUI connection error**: On first load failure, show "Conectando a ONPE..." message instead of empty charts
    - **Empty election data**: When `get_participantes()` returns empty list (204), show "Sin datos a nivel nacional" in the chart area
    - **0% counted**: When `actasContabilizadas == 0.0`, show "Conteo no iniciado" in progress header
  - Add `tests/test_error_handling.py`:
    - Test retry behavior with mocked sequential failures then success
    - Test stale data indicator appears after failed refresh
    - Test app doesn't crash when ALL API calls fail
    - Test app doesn't crash on rapid 'r' key presses (debounce or ignore while loading)
  - Polish:
    - Add color to charts: use plotext color support if available
    - Ensure long party names display correctly (truncation verified)
    - Add "Última actualización: HH:MM:SS" display that updates on each successful refresh
    - Add a simple "Cargando..." spinner or text during data fetch

  **Must NOT do**:
  - Do NOT add unlimited retries — max 3 with backoff
  - Do NOT cache data to disk — in-memory only
  - Do NOT add notification sounds or system alerts
  - Do NOT change the core architecture — only add error handling layers

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Error handling requires understanding the full data flow and testing multiple failure modes
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (after Task 8)
  - **Blocks**: Task 10
  - **Blocked By**: Task 8 (needs working app to add error handling)

  **References**:

  **Pattern References**:
  - `src/resultadosonpe/api_client.py:ONPEClient._get()` — Add retry logic here
  - `src/resultadosonpe/app.py:ElectionApp.refresh_data()` — Add error handling in worker

  **External References**:
  - urllib3 Retry: `from urllib3.util.retry import Retry; retry = Retry(total=3, backoff_factor=1, status_forcelist=[500,502,503,504]); http = urllib3.PoolManager(retries=retry)`
  - Textual notify: `self.notify("Error de conexión", severity="warning")` for non-intrusive error messages

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: Error handling tests pass
    Tool: Bash
    Preconditions: Error handling implemented
    Steps:
      1. Run: uv run pytest tests/test_error_handling.py -v
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
    Expected Result: All error handling tests pass
    Evidence: .sisyphus/evidence/task-9-error-tests.txt

  Scenario: App survives simulated API failure
    Tool: Bash
    Preconditions: App with error handling
    Steps:
      1. Run: uv run python -c "
         from unittest.mock import patch, MagicMock
         from resultadosonpe.api_client import ONPEClient
         import urllib3.exceptions
         client = ONPEClient()
         with patch.object(client, '_get', side_effect=urllib3.exceptions.MaxRetryError(None, 'url', 'reason')):
             result = client.get_participantes(10)
             print(f'RESULT ON ERROR: {result}')
         print('GRACEFUL ERROR HANDLING OK')
         "
      2. Assert stdout contains "GRACEFUL ERROR HANDLING OK"
    Expected Result: API errors are caught and handled gracefully
    Evidence: .sisyphus/evidence/task-9-api-failure-handling.txt
  ```

  **Evidence to Capture:**
  - [ ] task-9-error-tests.txt
  - [ ] task-9-api-failure-handling.txt

  **Commit**: YES (groups with Task 10)
  - Message: `feat(polish): error handling, edge cases, integration tests`
  - Files: `src/resultadosonpe/api_client.py (modified), src/resultadosonpe/app.py (modified), tests/test_error_handling.py`
  - Pre-commit: `uv run pytest -v`

- [ ] 10. Integration Test and Full App Smoke Test

  **What to do**:
  - Create `tests/test_integration.py` with end-to-end tests:
    - Test full data pipeline: fixture JSON → `ONPEClient` (mocked) → models → transforms → chart data ready
    - Test that `ElectionApp` can mount with mocked API client and display data
    - Test the complete refresh cycle with mocked data: mount app → trigger refresh → verify widgets updated
    - Test all 3 elections (10, 15, 12) flow through the full pipeline
  - Run the complete test suite:
    - `uv run pytest -v` — ALL tests must pass (unit + BDD + widget + integration + error handling)
    - Verify test count is reasonable (30+ tests total)
  - Perform a live smoke test (in tmux):
    - Launch app with real ONPE data
    - Verify all 3 charts render with real candidate/party names
    - Verify progress header shows real actas count
    - Verify auto-refresh fires (wait >30s)
    - Verify 'q' quits cleanly
    - Verify 'r' refreshes immediately
  - Clean up any research artifacts from project root (ensure only source code, tests, and configs remain)

  **Must NOT do**:
  - Do NOT skip the live smoke test — it's the final validation
  - Do NOT leave research JSON files in project root (they should be in tests/fixtures/ only)
  - Do NOT add new features — only verify what exists works

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Integration testing requires running the full stack and verifying everything works together
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (final task before verification)
  - **Blocks**: F1-F4 (final verification)
  - **Blocked By**: Tasks 8, 9

  **References**:

  **Pattern References**:
  - ALL source files in `src/resultadosonpe/` — integration test exercises the full stack
  - ALL test files in `tests/` — must all pass together

  **Acceptance Criteria**:

  **QA Scenarios (MANDATORY):**

  ```
  Scenario: Full test suite passes
    Tool: Bash
    Preconditions: All modules and tests implemented
    Steps:
      1. Run: uv run pytest -v --tb=short 2>&1
      2. Assert exit code 0
      3. Assert output contains "passed" and no "FAILED"
      4. Count total passed tests: should be >= 30
      5. Run: uv run pytest features/ -v 2>&1
      6. Assert exit code 0 for BDD tests
    Expected Result: Complete test suite passes with 30+ tests
    Failure Indicators: Any "FAILED", exit code != 0
    Evidence: .sisyphus/evidence/task-10-full-test-suite.txt

  Scenario: Live app smoke test with real ONPE data
    Tool: interactive_bash (tmux)
    Preconditions: App fully implemented, network access available
    Steps:
      1. Create tmux session: new-session -d -s onpe-smoke
      2. Send: send-keys -t onpe-smoke "uv run python -m resultadosonpe" Enter
      3. Wait 15 seconds for initial data load
      4. Capture: capture-pane -t onpe-smoke -p > .sisyphus/evidence/task-10-live-smoke.txt
      5. Assert captured output contains candidate or party names (e.g., "RENOVACIÓN" or "FUERZA" or "POPULAR")
      6. Assert captured output contains "%" (progress percentage)
      7. Assert NO traceback in output
      8. Send 'r': send-keys -t onpe-smoke "r"
      9. Wait 5 seconds
      10. Capture again: capture-pane -t onpe-smoke -p >> .sisyphus/evidence/task-10-live-smoke.txt
      11. Assert no traceback after refresh
      12. Send quit: send-keys -t onpe-smoke "q"
      13. Wait 2 seconds
      14. Verify process exited: send-keys -t onpe-smoke "" && capture-pane -t onpe-smoke -p | grep -c "resultadosonpe" should be 0
    Expected Result: App runs live with real ONPE data, all charts display, keyboard works
    Failure Indicators: Traceback, blank charts, hang on quit
    Evidence: .sisyphus/evidence/task-10-live-smoke.txt

  Scenario: Project root is clean
    Tool: Bash
    Preconditions: Integration complete
    Steps:
      1. Run: ls *.json *.txt 2>/dev/null | wc -l
      2. Assert count is 0 (no leftover research files in project root)
      3. Run: ls src/resultadosonpe/*.py | wc -l
      4. Assert count >= 5 (__init__, __main__, app, api_client, models, transforms, widgets)
    Expected Result: Clean project structure with no research artifacts
    Evidence: .sisyphus/evidence/task-10-clean-project.txt
  ```

  **Evidence to Capture:**
  - [ ] task-10-full-test-suite.txt
  - [ ] task-10-live-smoke.txt
  - [ ] task-10-clean-project.txt

  **Commit**: YES (groups with Task 9)
  - Message: `feat(polish): error handling, edge cases, integration tests`
  - Files: `tests/test_integration.py`
  - Pre-commit: `uv run pytest -v`

---

## Final Verification Wave (MANDATORY — after ALL implementation tasks)

> 4 review agents run in PARALLEL. ALL must APPROVE. Present consolidated results to user and get explicit "okay" before completing.

- [ ] F1. **Plan Compliance Audit** — `oracle`
  Read the plan end-to-end. For each "Must Have": verify implementation exists (read file, run command). For each "Must NOT Have": search codebase for forbidden patterns — reject with file:line if found. Check evidence files exist in `.sisyphus/evidence/`. Compare deliverables against plan.
  Output: `Must Have [N/N] | Must NOT Have [N/N] | Tasks [N/N] | VERDICT: APPROVE/REJECT`

- [ ] F2. **Code Quality Review** — `unspecified-high`
  Run `uv run pytest` + type checking. Review all source files for: `as any`/type ignoring, empty catches, print statements in production code, commented-out code, unused imports. Check AI slop: excessive comments, over-abstraction, generic names (data/result/item/temp).
  Output: `Tests [PASS/FAIL] | Files [N clean/N issues] | VERDICT`

- [ ] F3. **Real Manual QA** — `unspecified-high`
  Start from clean state. Launch `uv run python -m resultadosonpe` in tmux. Verify: all 3 charts render, auto-refresh fires after 30s, `q` quits, `r` refreshes. Test edge cases: resize terminal, rapid `r` presses. Save screenshots to `.sisyphus/evidence/final-qa/`.
  Output: `Scenarios [N/N pass] | Integration [N/N] | VERDICT`

- [ ] F4. **Scope Fidelity Check** — `deep`
  For each task: read spec, read actual code. Verify 1:1 — everything in spec was built, nothing beyond spec was built. Check "Must NOT do" compliance. Flag unaccounted files.
  Output: `Tasks [N/N compliant] | Unaccounted [CLEAN/N files] | VERDICT`

---

## Commit Strategy

| After Task(s) | Commit Message | Files | Pre-commit Check |
|---|---|---|---|
| 1 | `chore(project): scaffold uv project with deps and fixtures` | pyproject.toml, .gitignore, .python-version, tests/fixtures/*.json, src/ | `uv run python -c "import textual; import urllib3; print('OK')"` |
| 2+3 | `feat(models): add data models with TDD tests and BDD features` | src/resultadosonpe/models.py, tests/test_models.py, features/*.feature | `uv run pytest tests/test_models.py` |
| 4+5 | `feat(core): add API client and data transforms with TDD` | src/resultadosonpe/api_client.py, transforms.py, tests/test_api_client.py, test_transforms.py | `uv run pytest tests/` |
| 6 | `test(bdd): implement BDD step definitions` | features/steps/*.py | `uv run pytest features/` |
| 7+8 | `feat(tui): add election chart widget and main app` | src/resultadosonpe/app.py, widgets.py, __main__.py, tests/test_app.py | `uv run pytest` |
| 9+10 | `feat(polish): error handling, edge cases, integration tests` | multiple | `uv run pytest` |

---

## Success Criteria

### Verification Commands
```bash
uv run pytest -v                           # Expected: ALL PASSED, 0 failures
uv run pytest features/ -v                 # Expected: ALL BDD scenarios PASSED
uv run python -c "from resultadosonpe.app import ElectionApp; print('OK')"  # Expected: OK
timeout 10 uv run python -m resultadosonpe # Expected: TUI launches, shows charts (manual via tmux)
```

### Final Checklist
- [ ] All "Must Have" present
- [ ] All "Must NOT Have" absent
- [ ] `uv run pytest` passes all tests (unit + BDD + UI)
- [ ] App launches and displays 3 bar charts with real ONPE data
- [ ] Auto-refresh works (set_interval 30s)
- [ ] Keyboard shortcuts work (q=quit, r=refresh)
- [ ] API errors handled gracefully (no crashes)
- [ ] All HTTP calls use `run_worker()` (non-blocking)
