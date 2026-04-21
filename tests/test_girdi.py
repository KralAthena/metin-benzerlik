from pathlib import Path

import pytest
from metin_benzerlik.config import MAX_METIN_UZUNLUK
from metin_benzerlik.girdi import GirdiHatasi, cozum_db_yolu, dogrula_metin_uzunlugu


def test_dogrula_metin_uzunlugu_rejects_oversized():
    with pytest.raises(GirdiHatasi):
        dogrula_metin_uzunlugu("z" * (MAX_METIN_UZUNLUK + 1), "text1")


def test_cozum_db_yolu_relative_to_cwd(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    p = cozum_db_yolu("rel.db")
    assert p == (tmp_path / "rel.db").resolve()
