from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.batch_io import (
    iter_jsonl_pairs,
    text_write_stream,
    write_jsonl_record,
)
from metin_benzerlik.girdi import GirdiHatasi, dogrula_metin_cift

if TYPE_CHECKING:
    from metin_benzerlik.veritabani import BenzerlikRepository

logger = logging.getLogger(__name__)


def run_jsonl_batch(
    input_path: str | Path,
    output_path: str | None,
    *,
    repo: BenzerlikRepository | None,
    skip_errors: bool,
) -> int:
    """Process JSONL pairs; optional insert per row. Returns 1 if any line failed."""
    had_error = False
    with text_write_stream(output_path) as out:
        for line_no, t1, t2 in iter_jsonl_pairs(input_path):
            try:
                dogrula_metin_cift(t1, t2)
                sonuc = hesapla(t1, t2)
                rid: int | None = None
                if repo is not None:
                    rid = repo.insert(t1, t2, sonuc)
                rec = {
                    "line": line_no,
                    "ok": True,
                    "text1": t1,
                    "text2": t2,
                    "benzerlik_orani": sonuc.yuzde,
                    "layers": sonuc.as_dict(),
                    "id": rid,
                    "stored": repo is not None,
                }
                write_jsonl_record(out, rec)
            except (GirdiHatasi, ValueError) as e:
                had_error = True
                if skip_errors:
                    logger.warning("batch line %s: %s", line_no, e)
                    write_jsonl_record(
                        out,
                        {"line": line_no, "ok": False, "error": str(e)},
                    )
                else:
                    raise
    return 1 if had_error else 0
