# Contributing to resultadosonpe

Contributions are welcome. This document explains how to get started.

## Development setup

1. Fork and clone the repository:

   ```bash
   git clone https://github.com/<your-username>/resultadosonpe.git
   cd resultadosonpe
   ```

2. Install dependencies (requires [uv](https://docs.astral.sh/uv/) and
   Python 3.14+):

   ```bash
   uv sync --group dev
   ```

3. Install pre-commit hooks:

   ```bash
   uv run pre-commit install
   uv run pre-commit install --hook-type pre-push
   ```

## Code quality

All code must pass these checks before merging:

| Tool   | Purpose          | Command                                       |
|--------|------------------|-----------------------------------------------|
| ruff   | Linting          | `uv run ruff check src/ tests/ features/`     |
| ruff   | Formatting       | `uv run ruff format --check src/ tests/ features/` |
| mypy   | Type checking    | `uv run mypy src/resultadosonpe/`             |
| bandit | Security         | `uv run bandit -r src/resultadosonpe/ -s B101`|
| pytest | Tests            | `uv run pytest`                               |

Pre-commit hooks run ruff, mypy, and bandit automatically on commit.
Pytest runs on `git push` via the pre-push hook.

GitHub Actions CI runs all of the above on every push and pull request
to `main`.

## Code style

- Line length: 79 characters (enforced by ruff)
- All source code uses English variable and function names
- ONPE API JSON keys are mapped from Spanish to English in `from_dict`
  class methods
- User-facing strings use `_()` for i18n (see `i18n.py`)
- Type annotations required on all functions (enforced by mypy strict
  mode)

## Running tests

```bash
uv run pytest
```

Tests are organized as:

- `tests/` -- Unit and integration tests
- `features/` -- BDD tests using pytest-bdd

## Adding translations

Translation files live in `src/resultadosonpe/locales/`. To update the
Spanish translation:

1. Edit `src/resultadosonpe/locales/es/LC_MESSAGES/resultadosonpe.po`
2. Compile the `.mo` file:

   ```bash
   msgfmt src/resultadosonpe/locales/es/LC_MESSAGES/resultadosonpe.po \
     -o src/resultadosonpe/locales/es/LC_MESSAGES/resultadosonpe.mo
   ```

## Pull requests

1. Create a feature branch from `main`.
2. Make your changes with clear, focused commits.
3. Ensure all checks pass locally (`uv run pytest` and pre-commit).
4. Open a pull request against `main`.
5. Describe what changed and why in the PR description.
