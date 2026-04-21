from io import StringIO
from pathlib import Path

import pytest
from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.batch_io import (
    export_csv,
    iter_jsonl_pairs,
    process_batch_line,
)
from metin_benzerlik.veritabani import BenzerlikKaydi


def test_iter_jsonl_pairs(tmp_path: Path) -> None:
    p = tmp_path / "in.jsonl"
    p.write_text(
        '{"text1":"a","text2":"b"}\n#comment\n{"metin1":"x","metin2":"y"}\n',
        encoding="utf-8",
    )
    rows = list(iter_jsonl_pairs(p))
    assert rows == [(1, "a", "b"), (3, "x", "y")]


def test_process_batch_line_ok():
    r = process_batch_line(1, "x", "x", hesapla_fn=hesapla, skip_errors=False)
    assert r["ok"] is True
    assert r["benzerlik_orani"] == 100.0


def test_export_csv_roundtrip_fields():
    k = BenzerlikKaydi(
        id=1,
        metin1="a",
        metin2="b",
        benzerlik_orani=50.0,
        skor_kelime_ortakligi=0.5,
        skor_sira=0.5,
        skor_yapisal=0.5,
        skor_karakter=0.5,
        olusturulma="t",
    )
    buf = StringIO()
    export_csv([k], buf)
    assert "metin1" in buf.getvalue()
    assert "50.0" in buf.getvalue()


def test_iter_jsonl_invalid_json(tmp_path: Path) -> None:
    p = tmp_path / "bad.jsonl"
    p.write_text("{not json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid JSON"):
        list(iter_jsonl_pairs(p))


def test_iter_jsonl_non_string_fields(tmp_path: Path) -> None:
    p = tmp_path / "bad_types.jsonl"
    p.write_text('{"text1":1,"text2":"b"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="need text1/text2"):
        list(iter_jsonl_pairs(p))
