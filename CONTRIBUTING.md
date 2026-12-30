# Contributing

Thanks for considering a contribution to CodeAtlas.

## Before you start

- Search existing issues and pull requests.
- For substantial changes, open an issue to discuss the approach first.
- Keep changes focused and include tests for bug fixes or new behavior.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Checks

```bash
pytest
ruff check .
ruff format --check .
```

## Pull requests

Please include:
- A concise explanation of the problem and solution.
- Tests or a clear reason why tests are not applicable.
- Documentation updates when behavior or CLI options change.
- No generated reports, virtual environments, secrets or unrelated formatting changes.

By submitting a contribution, you agree that it may be distributed under the project's MIT license.
