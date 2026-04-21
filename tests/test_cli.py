import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "metin_benzerlik", *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_version_flag():
    r = _run("--version")
    assert r.returncode == 0
    assert r.stdout.strip()
    assert not r.stderr.strip()


def test_compare_json_stored_in_db():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "cli.db"
        r = _run(
            "compare",
            "--db",
            str(db),
            "--text1",
            "hello",
            "--text2",
            "hello",
            "--json",
        )
        assert r.returncode == 0, r.stderr
        assert '"stored": true' in r.stdout
        assert "100" in r.stdout or "100.0" in r.stdout


def test_compare_no_insert_json():
    r = _run(
        "compare",
        "--text1",
        "a",
        "--text2",
        "b",
        "--no-insert",
        "--json",
    )
    assert r.returncode == 0, r.stderr
    assert '"stored": false' in r.stdout


def test_history_empty_db():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "empty.db"
        r = _run("history", "--db", str(db), "-n", "3")
        assert r.returncode == 0
        assert "No records" in r.stdout


def test_stats_and_export_csv():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "s.db"
        _run(
            "compare",
            "--db",
            str(db),
            "--text1",
            "x",
            "--text2",
            "x",
            "--json",
        )
        r = _run("stats", "--db", str(db))
        assert r.returncode == 0
        assert "records=1" in r.stdout
        outp = Path(d) / "out.csv"
        r2 = _run("export", "--db", str(db), "--format", "csv", "--output", str(outp))
        assert r2.returncode == 0
        txt = outp.read_text(encoding="utf-8")
        assert "metin1" in txt


def test_batch_missing_input_file():
    r = _run(
        "batch",
        "--input",
        "does_not_exist_xyz.jsonl",
        "--output",
        "-",
        "--no-insert",
    )
    assert r.returncode == 2
    assert "not found" in r.stderr.lower() or "not found" in r.stdout.lower()


def test_cli_batch_no_insert():
    with tempfile.TemporaryDirectory() as d:
        inp = Path(d) / "in.jsonl"
        inp.write_text('{"text1":"z","text2":"z"}\n', encoding="utf-8")
        outp = Path(d) / "out.jsonl"
        r = _run(
            "batch",
            "--input",
            str(inp),
            "--output",
            str(outp),
            "--no-insert",
        )
        assert r.returncode == 0, r.stderr
        assert "100" in outp.read_text(encoding="utf-8")


def test_input_too_long_exits_2_direct_main():
    from metin_benzerlik.cli import main

    long_text = "x" * 100_001
    code = main(["compare", "--text1", long_text, "--text2", "a", "--no-insert"])
    assert code == 2
