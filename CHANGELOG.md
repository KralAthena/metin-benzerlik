# Changelog

## 1.2.3

- README baştan yazıldı: Türkçe odaklı özet, özellik tablosu, komutlar ve dokümantasyon linkleri; kod bloklarında kabuk yorumu yok.
- Kök dizindeki örnek üretim dosyaları (`dump.csv`, `scores.jsonl`) ve oluşturulmuş `metin_benzerlik.egg-info` / `.coverage` temizlendi.
- `.editorconfig` ve `.gitignore` içindeki açıklama yorumları kaldırıldı.

## 1.2.2

- Add root **MIT `LICENSE`** file and reference it from `pyproject.toml` (`license.file`).
- Refresh **README**: table of contents, static badges, quick start, clearer publishing note for the CI badge.
- Expand **`.gitignore`** for coverage artifacts, local SQLite files, and common generated CLI outputs.
- **CI**: `workflow_dispatch` and concurrency cancel-in-progress for faster feedback on stacked pushes.
- Add **Dependabot** (weekly) for GitHub Actions and pip dev dependencies.
- Add **`.editorconfig`** for consistent formatting across editors.
- **PyPI classifiers** and metadata polish (`authors`, keywords, development status).
- **SECURITY.md**: maintainer contact wording aligned with real author metadata.
- **Tests**: `iter_jsonl_pairs` rejects non-string `text1`/`text2` fields (keeps the coverage gate green on Python 3.13).

## 1.2.1

- Sample batch input: `examples/pairs.jsonl`.
- `batch`: catch missing `--input` file → stderr message + exit **2** (no traceback).
- `python -m metin_benzerlik`: `__main__.py` now uses `sys.exit(main())` so exit codes propagate.
- `--version`: fall back to `metin_benzerlik.__version__` if package metadata is missing.

## 1.2.0

- Split similarity layers into `metin_benzerlik/signals/` (temizleme + katmanlar); `algoritma` composes weights.
- Repository: `insert_many`, `count`, `stats`, `fetch_by_id`, `fetch_all`.
- CLI: `batch` (JSONL in/out), `export` (csv/jsonl), `stats`.
- Library: `batch_io`, `batch_runner` modules; property tests with Hypothesis.
- Docs: `docs/USER_GUIDE.md`, `SECURITY.md`; pre-commit config for Ruff.

## 1.1.1

- Renamed root entry script `metin_benzerlik_odevi.py` → `run_benzerlik.py` (same behavior: `main()` from the package CLI).

## 1.1.0

- CI workflow (Ruff, Ruff format check, Mypy, Pytest with coverage) on Python 3.10 and 3.12.
- Dev tooling: `ruff`, `mypy`, `pytest-cov` with `fail_under` coverage gate.
- Input limits: `MAX_METIN_UZUNLUK` (100_000 characters) with `GirdiHatasi` and CLI exit code `2`.
- `girdi.cozum_db_yolu` for resolved SQLite paths (relative to process cwd).
- SQLite `WAL` + `foreign_keys`; migration column adds logged at INFO.
- CLI: `--version` / `-V`, `--log-level`, `compare --no-insert`.
- Tests: subprocess CLI smoke, legacy DB migration, edge cases, `main()` long-input path.
