# User guide

## Installation

```bash
python -m pip install -e ".[dev]"
```

## Interactive workflow

```bash
python -m metin_benzerlik interactive
```

You will be prompted for two texts. The program:

1. Validates length limits
2. Computes the 4-layer score + weighted percentage
3. `INSERT`s into SQLite
4. `SELECT`s the last row and prints it (so the printed score is DB-backed)

## One-shot compare

Persist + print last inserted row:

```bash
python -m metin_benzerlik compare --text1 "hello" --text2 "hello" -v
```

Compute only (no SQLite write):

```bash
python -m metin_benzerlik compare --text1 "a" --text2 "b" --no-insert --json
```

## Batch processing (JSONL)

Input file format: **one JSON object per line** (JSONL). Each object must include either:

- `text1` and `text2`, or
- `metin1` and `metin2`

The repo includes a small sample at **`examples/pairs.jsonl`**. Each line is one JSON object:

```json
{"text1":"alpha","text2":"alpha"}
{"metin1":"beta","metin2":"gamma"}
```

Run:

```bash
python -m metin_benzerlik batch --input examples/pairs.jsonl --output scores.jsonl --db metin_benzerlik.db
```

If `--input` does not exist, the CLI exits with code **2** and prints a short hint (instead of a raw traceback).

- Add `--no-insert` to compute without persisting.
- Add `--skip-errors` to continue on bad lines; the process exits with status **1** if any line failed.

## Export stored rows

CSV:

```bash
python -m metin_benzerlik export --format csv --output dump.csv
```

JSONL:

```bash
python -m metin_benzerlik export --format jsonl --output dump.jsonl
```

Use `--limit 100` to cap rows. `--limit 0` means **all rows** (default).

## Stats

```bash
python -m metin_benzerlik stats
```

Prints `COUNT(*)` and min/max primary keys.

## Logging

All subcommands accept:

```bash
--log-level DEBUG
```

## Architecture modules

- `metin_benzerlik.signals`: normalization + per-layer metrics (no third-party similarity libs)
- `metin_benzerlik.algoritma`: `BenzerlikSonucu` + `hesapla()` composition
- `metin_benzerlik.veritabani`: SQLite repository + migrations + batch insert helpers
- `metin_benzerlik.batch_io` / `batch_runner`: JSONL IO + batch execution
