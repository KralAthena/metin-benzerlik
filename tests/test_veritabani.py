import sqlite3
import tempfile
from pathlib import Path

from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.veritabani import BenzerlikRepository


def test_insert_and_fetch_last_round_trip():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "t.db"
        repo = BenzerlikRepository(db)
        repo.init_schema()
        sonuc = hesapla("foo bar", "foo bar")
        rid = repo.insert("foo bar", "foo bar", sonuc)
        assert rid >= 1
        last = repo.fetch_last()
        assert last is not None
        assert last.metin1 == "foo bar"
        assert last.metin2 == "foo bar"
        assert last.benzerlik_orani == 100.0
        assert last.skor_kelime_ortakligi is not None
        assert last.olusturulma is not None


def test_fetch_recent_order():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "t.db"
        repo = BenzerlikRepository(db)
        repo.init_schema()
        repo.insert("a", "b", hesapla("a", "b"))
        repo.insert("c", "d", hesapla("c", "d"))
        rows = repo.fetch_recent(2)
        assert len(rows) == 2
        assert rows[0].metin1 == "c"
        assert rows[1].metin1 == "a"


def test_migration_adds_columns_from_legacy_four_column_table():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "legacy.db"
        conn = sqlite3.connect(db)
        conn.execute(
            """
            CREATE TABLE benzerlikler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metin1 TEXT,
                metin2 TEXT,
                benzerlik_orani REAL
            )
            """,
        )
        conn.commit()
        conn.close()

        repo = BenzerlikRepository(db)
        repo.init_schema()

        conn = sqlite3.connect(db)
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(benzerlikler)")
        cols = [r[1] for r in cur.fetchall()]
        conn.close()

        assert "olusturulma" in cols
        assert "skor_kelime_ortakligi" in cols
