# Architecture

## Invariants

- **No third-party similarity libraries** at runtime. Layer scores live in `metin_benzerlik/signals/` (`temizleme.py`, `katmanlar.py`); `algoritma.py` only composes weights and builds `BenzerlikSonucu`.
- **Persistence** uses SQLite via `BenzerlikRepository` (`metin_benzerlik/veritabani.py`).
- **Schema evolution**: existing databases may only have early columns; missing columns are added with `PRAGMA table_info` + `ALTER TABLE`.

## High-level flow

```mermaid
flowchart LR
  subgraph cliLayer [CLI]
    argparse[argparse_commands]
  end
  subgraph coreLayer [Core]
    girdi[girdi_validation]
    signals[signals_layers]
    hesapla[algoritma_compose]
    repo[BenzerlikRepository]
  end
  subgraph dataLayer [SQLite]
    dbfile[(metin_benzerlik.db)]
  end
  argparse --> girdi
  argparse --> hesapla
  argparse --> repo
  argparse --> signals
  girdi --> hesapla
  signals --> hesapla
  hesapla --> repo
  repo --> dbfile
```

## Similarity pipeline

1. **Normalize** (`signals.temizleme.metin_temizle`): lowercase, drop `string.punctuation` characters.
2. **Four signals** in `[0, 1]` (`signals.katmanlar`): word-overlap on unique tokens, first-index order agreement, structural `min/max` on counts and mean token length, same-index character matches on cleaned strings.
3. **Weighted sum** in `algoritma.hesapla` using `Agirliklar` (default `0.40 / 0.25 / 0.15 / 0.20`), scaled to `[0, 100]` with two decimal places.

## Batch and export

- `batch_io.py`: JSONL pair iteration, CSV/JSONL export helpers, `text_write_stream` context manager.
- `batch_runner.py`: orchestrates line-by-line scoring and optional `INSERT` per row.

## SQLite connection policy

On each connection:

- `PRAGMA foreign_keys=ON`
- `PRAGMA journal_mode=WAL`

Migration steps are logged at INFO when a column is added.

## CLI notes

- `batch`, `export`, `stats` for operational workflows beyond single-pair `compare`.
- `--no-insert` on `compare` computes scores only (no DB round-trip for display).
- Default `compare` / `interactive` paths persist then **read back** the last row for display (or JSON with `"stored": true`).
- `--log-level` controls stderr logging for repository and pragma setup.
