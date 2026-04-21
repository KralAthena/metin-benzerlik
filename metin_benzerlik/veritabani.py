from __future__ import annotations

import logging
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from metin_benzerlik.algoritma import BenzerlikSonucu
from metin_benzerlik.config import TABLE_NAME

logger = logging.getLogger(__name__)

_SELECT_KAYIT = (
    "SELECT id, metin1, metin2, benzerlik_orani, "
    "skor_kelime_ortakligi, skor_sira, skor_yapisal, skor_karakter, olusturulma"
)


@dataclass(frozen=True)
class DepoIstatistik:
    kayit_sayisi: int
    min_id: int | None
    max_id: int | None


@dataclass(frozen=True)
class BenzerlikKaydi:
    id: int
    metin1: str
    metin2: str
    benzerlik_orani: float
    skor_kelime_ortakligi: float | None
    skor_sira: float | None
    skor_yapisal: float | None
    skor_karakter: float | None
    olusturulma: str | None


class BenzerlikRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _apply_pragmas(self, conn: sqlite3.Connection) -> None:
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.execute("PRAGMA journal_mode=WAL")
        row = cur.fetchone()
        if row is not None:
            logger.info("SQLite journal_mode=%s", row[0])

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        self._apply_pragmas(conn)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metin1 TEXT NOT NULL,
                    metin2 TEXT NOT NULL,
                    benzerlik_orani REAL NOT NULL,
                    skor_kelime_ortakligi REAL,
                    skor_sira REAL,
                    skor_yapisal REAL,
                    skor_karakter REAL,
                    olusturulma TEXT
                )
                """
            )
            self._ensure_extra_columns(conn)
        logger.debug("Schema ready for %s", self._db_path)

    def _ensure_extra_columns(self, conn: sqlite3.Connection) -> None:
        cur = conn.cursor()
        cur.execute(f"PRAGMA table_info({TABLE_NAME})")
        existing = {row[1] for row in cur.fetchall()}
        alters: list[tuple[str, str]] = [
            ("skor_kelime_ortakligi", "REAL"),
            ("skor_sira", "REAL"),
            ("skor_yapisal", "REAL"),
            ("skor_karakter", "REAL"),
            ("olusturulma", "TEXT"),
        ]
        for col, ddl in alters:
            if col not in existing:
                cur.execute(
                    f"ALTER TABLE {TABLE_NAME} ADD COLUMN {col} {ddl}",
                )
                logger.info("Migration: added column %s to %s", col, TABLE_NAME)

    def insert(
        self,
        metin1: str,
        metin2: str,
        sonuc: BenzerlikSonucu,
    ) -> int:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"""
                INSERT INTO {TABLE_NAME} (
                    metin1, metin2, benzerlik_orani,
                    skor_kelime_ortakligi, skor_sira, skor_yapisal, skor_karakter,
                    olusturulma
                ) VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
                """,
                (
                    metin1,
                    metin2,
                    sonuc.yuzde,
                    sonuc.kelime_ortakligi,
                    sonuc.sira,
                    sonuc.yapisal,
                    sonuc.karakter,
                ),
            )
            rid = cur.lastrowid
            if rid is None:
                msg = "INSERT did not produce rowid"
                raise RuntimeError(msg)
            new_id = int(rid)
            logger.info("Inserted benzerlik row id=%s", new_id)
            return new_id

    def insert_many(
        self,
        rows: Sequence[tuple[str, str, BenzerlikSonucu]],
    ) -> list[int]:
        if not rows:
            return []
        ids: list[int] = []
        with self._connect() as conn:
            cur = conn.cursor()
            for m1, m2, s in rows:
                cur.execute(
                    f"""
                    INSERT INTO {TABLE_NAME} (
                        metin1, metin2, benzerlik_orani,
                        skor_kelime_ortakligi, skor_sira, skor_yapisal, skor_karakter,
                        olusturulma
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
                    """,
                    (
                        m1,
                        m2,
                        s.yuzde,
                        s.kelime_ortakligi,
                        s.sira,
                        s.yapisal,
                        s.karakter,
                    ),
                )
                rid = cur.lastrowid
                if rid is None:
                    msg = "INSERT did not produce rowid"
                    raise RuntimeError(msg)
                ids.append(int(rid))
        logger.info("Batch insert: %s rows", len(ids))
        return ids

    def count(self) -> int:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
            row = cur.fetchone()
            if row is None:
                return 0
            return int(cast(Any, row[0]))

    def stats(self) -> DepoIstatistik:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"SELECT COUNT(*), MIN(id), MAX(id) FROM {TABLE_NAME}",
            )
            row = cur.fetchone()
            if row is None:
                return DepoIstatistik(0, None, None)
            c = int(cast(Any, row[0]))
            mn = row[1]
            mx = row[2]
            return DepoIstatistik(
                c,
                int(cast(Any, mn)) if mn is not None else None,
                int(cast(Any, mx)) if mx is not None else None,
            )

    def fetch_by_id(self, row_id: int) -> BenzerlikKaydi | None:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"{_SELECT_KAYIT} FROM {TABLE_NAME} WHERE id = ?",
                (row_id,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            return self._row_to_kayit(row)

    def fetch_all(self, limit: int | None = None) -> list[BenzerlikKaydi]:
        """Return rows ordered by id ascending. limit None or 0 = no LIMIT."""
        with self._connect() as conn:
            cur = conn.cursor()
            if limit is None or limit == 0:
                cur.execute(
                    f"{_SELECT_KAYIT} FROM {TABLE_NAME} ORDER BY id ASC",
                )
            else:
                cur.execute(
                    f"{_SELECT_KAYIT} FROM {TABLE_NAME} ORDER BY id ASC LIMIT ?",
                    (limit,),
                )
            return [self._row_to_kayit(r) for r in cur.fetchall()]

    def fetch_last(self) -> BenzerlikKaydi | None:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"{_SELECT_KAYIT} FROM {TABLE_NAME} ORDER BY id DESC LIMIT 1",
            )
            row = cur.fetchone()
            if row is None:
                return None
            return self._row_to_kayit(row)

    def fetch_recent(self, limit: int = 10) -> list[BenzerlikKaydi]:
        if limit < 1:
            msg = "limit must be >= 1"
            raise ValueError(msg)
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"{_SELECT_KAYIT} FROM {TABLE_NAME} ORDER BY id DESC LIMIT ?",
                (limit,),
            )
            return [self._row_to_kayit(r) for r in cur.fetchall()]

    @staticmethod
    def _row_to_kayit(row: sqlite3.Row) -> BenzerlikKaydi:
        return BenzerlikKaydi(
            id=int(cast(Any, row["id"])),
            metin1=str(cast(Any, row["metin1"])),
            metin2=str(cast(Any, row["metin2"])),
            benzerlik_orani=float(cast(Any, row["benzerlik_orani"])),
            skor_kelime_ortakligi=_maybe_float(row["skor_kelime_ortakligi"]),
            skor_sira=_maybe_float(row["skor_sira"]),
            skor_yapisal=_maybe_float(row["skor_yapisal"]),
            skor_karakter=_maybe_float(row["skor_karakter"]),
            olusturulma=row["olusturulma"] if row["olusturulma"] is not None else None,
        )


def _maybe_float(v: object) -> float | None:
    if v is None:
        return None
    return float(cast(Any, v))


def veritabani_olustur(db_path: str | Path | None = None) -> BenzerlikRepository:
    from metin_benzerlik.config import DEFAULT_DB_PATH

    repo = BenzerlikRepository(db_path or DEFAULT_DB_PATH)
    repo.init_schema()
    return repo
