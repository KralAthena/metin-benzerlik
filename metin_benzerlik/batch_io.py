from __future__ import annotations

import csv
import json
import logging
import sys
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TextIO

from metin_benzerlik.algoritma import BenzerlikSonucu
from metin_benzerlik.girdi import GirdiHatasi, dogrula_metin_cift
from metin_benzerlik.veritabani import BenzerlikKaydi

logger = logging.getLogger(__name__)


def _open_text_read(path: str | Path) -> TextIO:
    return Path(path).open("r", encoding="utf-8")


def iter_jsonl_pairs(path: str | Path) -> Iterator[tuple[int, str, str]]:
    """Yield (line_no, text1, text2) from JSONL; keys text1/text2 or metin1/metin2."""
    with _open_text_read(path) as f:
        for n, line in enumerate(f, start=1):
            raw = line.strip()
            if not raw or raw.startswith("#"):
                continue
            try:
                obj: dict[str, Any] = json.loads(raw)
            except json.JSONDecodeError as e:
                msg = f"line {n}: invalid JSON ({e})"
                raise ValueError(msg) from e
            a = obj.get("text1", obj.get("metin1"))
            b = obj.get("text2", obj.get("metin2"))
            if not isinstance(a, str) or not isinstance(b, str):
                msg = f"line {n}: need text1/text2 or metin1/metin2 strings"
                raise ValueError(msg)
            yield n, a, b


def process_batch_line(
    line_no: int,
    text1: str,
    text2: str,
    *,
    hesapla_fn: Callable[..., BenzerlikSonucu],
    skip_errors: bool,
) -> dict[str, Any]:
    try:
        dogrula_metin_cift(text1, text2)
        sonuc = hesapla_fn(text1, text2)
        return {
            "line": line_no,
            "ok": True,
            "text1": text1,
            "text2": text2,
            "benzerlik_orani": sonuc.yuzde,
            "layers": sonuc.as_dict(),
        }
    except (GirdiHatasi, ValueError) as e:
        if skip_errors:
            logger.warning("line %s skipped: %s", line_no, e)
            return {"line": line_no, "ok": False, "error": str(e)}
        raise


def write_jsonl_record(f: TextIO, record: dict[str, Any]) -> None:
    f.write(json.dumps(record, ensure_ascii=False) + "\n")


def export_csv(rows: Sequence[BenzerlikKaydi], sink: TextIO) -> None:
    w = csv.writer(sink)
    w.writerow(
        [
            "id",
            "metin1",
            "metin2",
            "benzerlik_orani",
            "skor_kelime_ortakligi",
            "skor_sira",
            "skor_yapisal",
            "skor_karakter",
            "olusturulma",
        ],
    )
    for r in rows:
        w.writerow(
            [
                r.id,
                r.metin1,
                r.metin2,
                r.benzerlik_orani,
                r.skor_kelime_ortakligi,
                r.skor_sira,
                r.skor_yapisal,
                r.skor_karakter,
                r.olusturulma or "",
            ],
        )


def export_jsonl(rows: Sequence[BenzerlikKaydi], sink: TextIO) -> None:
    for r in rows:
        sink.write(
            json.dumps(
                {
                    "id": r.id,
                    "metin1": r.metin1,
                    "metin2": r.metin2,
                    "benzerlik_orani": r.benzerlik_orani,
                    "skor_kelime_ortakligi": r.skor_kelime_ortakligi,
                    "skor_sira": r.skor_sira,
                    "skor_yapisal": r.skor_yapisal,
                    "skor_karakter": r.skor_karakter,
                    "olusturulma": r.olusturulma,
                },
                ensure_ascii=False,
            )
            + "\n",
        )


@contextmanager
def text_write_stream(path: str | None) -> Iterator[TextIO]:
    if path is None or path == "-":
        yield sys.stdout
    else:
        with Path(path).open("w", encoding="utf-8", newline="") as handle:
            yield handle
