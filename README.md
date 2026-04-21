# metin-benzerlik

Çok katmanlı, **açıklanabilir** metin benzerliği: dört sinyalin ağırlıklı birleşimi, **SQLite** ile kalıcılık, **JSONL toplu işlem** ve **CSV/JSONL dışa aktarma**. Çalışma zamanında **yalnızca standart kütüphane** (harici NLP / fuzzy / benzerlik kütüphanesi yok).

**English:** Multi-layer text similarity with SQLite, migrations-aware schema, CLI (`compare`, `batch`, `export`, `stats`, `history`), property tests (Hypothesis), Ruff, Mypy, pytest + coverage gate, GitHub Actions.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![CI](https://github.com/KralAthena/metin-benzerlik/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/KralAthena/metin-benzerlik/actions/workflows/ci.yml)

---

## Özellikler

| Alan | Ne sunuyor? |
|------|----------------|
| Skor | Kelime örtüşmesi, sıra hizası, yapısal oranlar, pozisyon bazlı karakter; varsayılan ağırlıklar `0.40 / 0.25 / 0.15 / 0.20` → yüzde `[0, 100]`, 2 ondalık |
| Veri | Katman skorları + `olusturulma` ile birlikte kayıt; eski `.db` dosyaları için şema uyumu |
| Operasyon | Metin başına **100.000** karakter sınırı; ihlalde CLI çıkış kodu **2** |
| Araçlar | `batch` (JSONL), `export` (csv / jsonl), `stats`, `history`, `--no-insert`, `--json` |

---

## Kurulum

```bash
cd "python proje"
python -m pip install -e ".[dev]"
```

Windows’ta çoğu kurulumda `py -3` kullanmak da aynı işi görür.

---

## Hızlı başlangıç

```bash
python -m metin_benzerlik --version
python -m metin_benzerlik compare --text1 "merhaba dünya" --text2 "merhaba dünya" --json
```

---

## CLI

**Giriş (etkileşimli, son satırı veritabanından yazdırır)**

```bash
python -m metin_benzerlik interactive
```

**Tek seferlik karşılaştırma**

```bash
python -m metin_benzerlik compare --text1 "hello world" --text2 "hello world" -v
python -m metin_benzerlik compare --text1 "a" --text2 "b" --no-insert --json
python -m metin_benzerlik compare --text1 "a b" --text2 "a b c" --json
```

**Toplu işlem (satır başına bir JSON nesnesi: `text1`/`text2` veya `metin1`/`metin2`)**

```bash
python -m metin_benzerlik batch --input examples/pairs.jsonl --output scores.jsonl --db metin_benzerlik.db
```

**Geçmiş, dışa aktarma, özet**

```bash
python -m metin_benzerlik history -n 5 --db ./custom.db
python -m metin_benzerlik export --format csv --output dump.csv --db ./app.db
python -m metin_benzerlik stats --db ./app.db
```

**Kurulum sonrası konsol komutu**

```bash
metin-benzerlik interactive --db metin_benzerlik.db
```

**Kök betik**

```bash
python run_benzerlik.py
```

---

## Python API

```python
from metin_benzerlik import hesapla, BenzerlikRepository
from metin_benzerlik.config import DEFAULT_DB_PATH

repo = BenzerlikRepository(DEFAULT_DB_PATH)
repo.init_schema()
sonuc = hesapla("merhaba", "merhaba")
repo.insert("merhaba", "merhaba", sonuc)
print(repo.fetch_last())
```

---

## Geliştirici kontrolleri

```bash
python -m ruff check metin_benzerlik tests
python -m ruff format --check metin_benzerlik tests
python -m mypy metin_benzerlik
python -m pytest tests/ -q --cov=metin_benzerlik --cov-branch
```

Coverage eşiği `pyproject.toml` içinde `[tool.coverage.report]` altında tanımlı.

---

## Dokümantasyon

| Dosya | İçerik |
|-------|--------|
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | CLI akışları |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Modül ve veri akışı |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Kurulum ve PR kontrol listesi |
| [SECURITY.md](SECURITY.md) | Tehdit modeli ve bildirim |
| [CHANGELOG.md](CHANGELOG.md) | Sürüm notları |

---

## Lisans

MIT — ayrıntılar için [LICENSE](LICENSE).
