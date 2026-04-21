from __future__ import annotations

from pathlib import Path

from metin_benzerlik.config import DEFAULT_DB_PATH, MAX_METIN_UZUNLUK


class GirdiHatasi(ValueError):
    """Raised when CLI or API input violates documented limits."""


def dogrula_metin_uzunlugu(metin: str, etiket: str = "input") -> None:
    if len(metin) > MAX_METIN_UZUNLUK:
        msg = (
            f"{etiket} exceeds maximum length ({MAX_METIN_UZUNLUK} characters). "
            "Shorten the text or raise MAX_METIN_UZUNLUK in config for local use."
        )
        raise GirdiHatasi(msg)


def dogrula_metin_cift(metin1: str, metin2: str) -> None:
    dogrula_metin_uzunlugu(metin1, "text1")
    dogrula_metin_uzunlugu(metin2, "text2")


def cozum_db_yolu(db_arg: str | None, *, cwd: Path | None = None) -> Path:
    """Resolve DB path; relative paths use cwd (default: process cwd)."""
    base = cwd if cwd is not None else Path.cwd()
    if db_arg is None:
        return DEFAULT_DB_PATH.expanduser().resolve()
    p = Path(db_arg).expanduser()
    if not p.is_absolute():
        return (base / p).resolve()
    return p.resolve()
