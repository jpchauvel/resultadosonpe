# AGENTS.md - resultadosonpe

## Project overview

TUI application displaying live Peru election results from the ONPE API.
Built with Python 3.14, Textual, and plotext.

## Repository structure

```
src/resultadosonpe/   Application source code
tests/                Unit and integration tests
features/             BDD tests (pytest-bdd)
.github/              CI workflows and dependabot config
```

## Key conventions

- **Language**: All code uses English names. ONPE API Spanish JSON keys
  are mapped to English in `from_dict()` class methods on models.
- **Line length**: 79 characters (ruff).
- **Type safety**: mypy strict mode. No `as any` / `type: ignore`
  suppression.
- **i18n**: All user-facing strings wrapped in `_()` from `i18n.py`.
  Translations in `locales/`.
- **Tests**: Run with `uv run pytest`. Unit tests in `tests/`, BDD in
  `features/`.

## Tooling

| Tool   | Config location     | Purpose            |
|--------|---------------------|--------------------|
| ruff   | pyproject.toml      | Lint + format      |
| mypy   | pyproject.toml      | Type checking      |
| bandit | pyproject.toml      | Security scanning  |
| pytest | pyproject.toml      | Test runner        |

## ONPE API

- Base URL: `https://resultadoelectoral.onpe.gob.pe/presentacion-backend/`
- May return HTML instead of JSON (CloudFront/Angular SPA fallback).
  The API client handles this.
- Key endpoints: active process, elections, candidates, totals.

## Key mapping (ONPE Spanish -> English)

| JSON key                    | Python field           |
|-----------------------------|------------------------|
| fechaProceso                | process_date           |
| idEleccion                  | election_id            |
| actasContabilizadas         | tallied_records_pct    |
| totalActas                  | total_records          |
| nombreAgrupacionPolitica    | party_name             |
| porcentajeVotosValidos      | valid_votes_pct        |
| nombreCandidato             | candidate_name         |

## Build and deploy

- Build system: hatchling
- Install: `uvx resultadosonpe` or `uv tool install resultadosonpe`
- Entry point: `resultadosonpe.__main__:main`
