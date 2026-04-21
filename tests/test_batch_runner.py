import json
from pathlib import Path

from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.batch_runner import run_jsonl_batch
from metin_benzerlik.veritabani import BenzerlikRepository


def test_run_jsonl_batch_no_insert(tmp_path: Path) -> None:
    inp = tmp_path / "i.jsonl"
    inp.write_text('{"text1":"hi","text2":"hi"}\n', encoding="utf-8")
    out = tmp_path / "o.jsonl"
    code = run_jsonl_batch(inp, str(out), repo=None, skip_errors=False)
    assert code == 0
    line = out.read_text(encoding="utf-8").strip()
    obj = json.loads(line)
    assert obj["stored"] is False
    assert obj["benzerlik_orani"] == 100.0


def test_run_jsonl_batch_with_insert(tmp_path: Path) -> None:
    db = tmp_path / "b.db"
    repo = BenzerlikRepository(db)
    repo.init_schema()
    inp = tmp_path / "i.jsonl"
    inp.write_text('{"text1":"a","text2":"a"}\n', encoding="utf-8")
    out = tmp_path / "o.jsonl"
    code = run_jsonl_batch(inp, str(out), repo=repo, skip_errors=False)
    assert code == 0
    obj = json.loads(out.read_text(encoding="utf-8").strip())
    assert obj["stored"] is True
    assert obj["id"] is not None
    assert hesapla("a", "a").yuzde == 100.0
