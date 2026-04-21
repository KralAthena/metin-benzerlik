# Security

## Supported versions

Only the latest minor release in this repository is actively maintained for security fixes.

## Reporting a vulnerability

Please open a **private** security advisory on GitHub. If that is not possible, contact the maintainer named in `pyproject.toml` (`authors`).

Include:

- A minimal reproduction (CLI command or Python snippet)
- Expected vs actual behavior
- Whether untrusted input can reach SQLite file paths (`--db`) or batch JSONL files

## Threat model notes

- **SQLite path (`--db`)**: callers can point to arbitrary paths on the machine running the CLI. Treat this like any local file write capability.
- **Input size**: texts are capped by `MAX_METIN_UZUNLUK` to reduce accidental denial-of-service from huge pastes.
- **No network surface**: this package does not start a server or open outbound connections.

## Dependency policy

Runtime dependencies are **stdlib only**. Dev dependencies (`ruff`, `mypy`, `pytest`, `hypothesis`) are not shipped to end users via the library itself.
