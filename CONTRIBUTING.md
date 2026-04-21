# Contributing

## Setup

```bash
python -m pip install -e ".[dev]"
```

On Windows, `py -3 -m pip install -e ".[dev]"` is equivalent if the `python` launcher is easier to reach than `python` on `PATH`.

Optional local hooks:

```bash
python -m pip install pre-commit
pre-commit install
```

## Checks (run before a PR)

```bash
python -m ruff check metin_benzerlik tests
python -m ruff format --check metin_benzerlik tests
python -m mypy metin_benzerlik
python -m pytest tests/ -q --cov=metin_benzerlik --cov-branch
```

Coverage must meet the `fail_under` value in `pyproject.toml` (`[tool.coverage.report]`).

## PR checklist

- [ ] Tests added or updated for behavior changes
- [ ] Ruff and mypy clean
- [ ] No third-party similarity / fuzzy / NLP libraries in runtime code (stdlib only)
- [ ] `CHANGELOG.md` updated for user-visible changes

## Project layout

- `metin_benzerlik/` — library and CLI (`signals/`, `batch_io.py`, `batch_runner.py`, …)
- `tests/` — pytest + Hypothesis (`conftest.py` loads a fast CI profile)
- `docs/` — architecture and user guide
- `.github/workflows/ci.yml` — CI on push/PR
- `.pre-commit-config.yaml` — Ruff (optional)
