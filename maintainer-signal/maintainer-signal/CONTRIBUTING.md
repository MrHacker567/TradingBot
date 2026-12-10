# Contributing

Thanks for helping improve Maintainer Signal. Contributions should make repository evidence more accurate, actionable, and understandable.

## Before opening a pull request

1. Open an issue for substantial changes so the approach can be discussed.
2. Keep the tool local-first and read-only.
3. Do not execute code from repositories being scanned.
4. Add or update tests for behavior changes.
5. Update documentation when CLI behavior or report semantics change.

## Development setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

## Pull requests

- Keep changes focused.
- Explain the problem and the behavior change.
- Include test evidence.
- Call out compatibility or security implications.
- Never include tokens, private repository data, or personal information in fixtures.

## Adding a check

Each check should have a stable key, a clear evidence rule, a weight justified by user value, and a concrete recommendation. Avoid claims that cannot be verified from local files. Update tests and the README check table.
