from __future__ import annotations

import argparse
import importlib.metadata
import json
import sys
from collections.abc import Callable
from typing import Any

from metin_benzerlik.algoritma import BenzerlikSonucu, hesapla
from metin_benzerlik.batch_io import export_csv, export_jsonl, text_write_stream
from metin_benzerlik.batch_runner import run_jsonl_batch
from metin_benzerlik.config import DEFAULT_DB_PATH
from metin_benzerlik.girdi import GirdiHatasi, cozum_db_yolu, dogrula_metin_cift
from metin_benzerlik.log_setup import configure_logging
from metin_benzerlik.veritabani import BenzerlikKaydi, BenzerlikRepository


def _version_string() -> str:
    try:
        return importlib.metadata.version("metin-benzerlik")
    except importlib.metadata.PackageNotFoundError:
        from metin_benzerlik import __version__

        return __version__


def _repo_from_args(args: argparse.Namespace) -> BenzerlikRepository:
    db = cozum_db_yolu(args.db)
    repo = BenzerlikRepository(db)
    repo.init_schema()
    return repo


def cmd_interactive(args: argparse.Namespace) -> int:
    repo = _repo_from_args(args)
    print(
        "Enter two texts; similarity is computed, stored, then read back from SQLite.",
    )
    m1 = input("Text 1: ")
    m2 = input("Text 2: ")
    dogrula_metin_cift(m1, m2)
    sonuc = hesapla(m1, m2)
    repo.insert(m1, m2, sonuc)
    kayit = repo.fetch_last()
    if kayit is None:
        print("No row returned from database.", file=sys.stderr)
        return 1
    _print_record_from_db(kayit, verbose=args.verbose)
    return 0


def _print_computed_only(sonuc: BenzerlikSonucu, *, verbose: bool) -> None:
    print()
    print("--- Computed similarity (not persisted) ---")
    print(f"Similarity: %{sonuc.yuzde:.2f}")
    if verbose:
        print("  Layer scores (0-1):")
        print(f"    word overlap : {sonuc.kelime_ortakligi:.4f}")
        print(f"    order        : {sonuc.sira:.4f}")
        print(f"    structural   : {sonuc.yapisal:.4f}")
        print(f"    character    : {sonuc.karakter:.4f}")
    print("-------------------------------------------")


def cmd_compare(args: argparse.Namespace) -> int:
    dogrula_metin_cift(args.text1, args.text2)
    sonuc = hesapla(args.text1, args.text2)

    if args.no_insert:
        if args.json:
            out: dict[str, Any] = {**sonuc.as_dict(), "stored": False}
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            _print_computed_only(sonuc, verbose=args.verbose)
        return 0

    repo = _repo_from_args(args)
    repo.insert(args.text1, args.text2, sonuc)
    kayit = repo.fetch_last()
    if kayit is None:
        print("No row returned from database.", file=sys.stderr)
        return 1
    if args.json:
        print(
            json.dumps(
                {
                    "id": kayit.id,
                    "metin1": kayit.metin1,
                    "metin2": kayit.metin2,
                    "benzerlik_orani": kayit.benzerlik_orani,
                    "skor_kelime_ortakligi": kayit.skor_kelime_ortakligi,
                    "skor_sira": kayit.skor_sira,
                    "skor_yapisal": kayit.skor_yapisal,
                    "skor_karakter": kayit.skor_karakter,
                    "olusturulma": kayit.olusturulma,
                    "stored": True,
                },
                ensure_ascii=False,
                indent=2,
            ),
        )
    else:
        _print_record_from_db(kayit, verbose=args.verbose)
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    repo = None if args.no_insert else _repo_from_args(args)
    try:
        return run_jsonl_batch(
            args.input,
            args.output,
            repo=repo,
            skip_errors=args.skip_errors,
        )
    except FileNotFoundError as e:
        path_hint = getattr(e, "filename", None) or args.input
        print(
            f"Input file not found: {path_hint!r}. "
            "Create it or use the sample: examples/pairs.jsonl",
            file=sys.stderr,
        )
        return 2


def cmd_export(args: argparse.Namespace) -> int:
    repo = _repo_from_args(args)
    limit = args.limit if args.limit and args.limit > 0 else None
    rows = repo.fetch_all(limit)
    with text_write_stream(args.output) as out:
        if args.format == "csv":
            export_csv(rows, out)
        else:
            export_jsonl(rows, out)
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    repo = _repo_from_args(args)
    st = repo.stats()
    print(f"records={st.kayit_sayisi} min_id={st.min_id} max_id={st.max_id}")
    return 0


def cmd_history(args: argparse.Namespace) -> int:
    repo = _repo_from_args(args)
    rows = repo.fetch_recent(args.limit)
    if not rows:
        print("No records.")
        return 0
    for r in rows:
        ts = r.olusturulma or "—"
        print(f"[{r.id}] {ts}  score={r.benzerlik_orani}%")
        a_suffix = "…" if len(r.metin1) > 120 else ""
        b_suffix = "…" if len(r.metin2) > 120 else ""
        print(f"  A: {r.metin1[:120]}{a_suffix}")
        print(f"  B: {r.metin2[:120]}{b_suffix}")
        print()
    return 0


def _print_record_from_db(kayit: BenzerlikKaydi, *, verbose: bool) -> None:
    print()
    print("--- Last row (from SELECT) ---")
    print("Text 1:", kayit.metin1)
    print("Text 2:", kayit.metin2)
    print(f"Similarity: %{kayit.benzerlik_orani:.2f}")
    if verbose and kayit.skor_kelime_ortakligi is not None:
        print("  Layer scores (0-1, stored in DB):")
        print(f"    word overlap : {kayit.skor_kelime_ortakligi:.4f}")
        print(f"    order        : {kayit.skor_sira:.4f}")
        print(f"    structural   : {kayit.skor_yapisal:.4f}")
        print(f"    character    : {kayit.skor_karakter:.4f}")
    if kayit.olusturulma:
        print("  created_at:", kayit.olusturulma)
    print("------------------------------")


def _add_db_arg(ap: argparse.ArgumentParser) -> None:
    ap.add_argument(
        "--db",
        type=str,
        default=None,
        help=f"SQLite file path (default: {DEFAULT_DB_PATH})",
    )


def _add_log_level(ap: argparse.ArgumentParser) -> None:
    ap.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="WARNING",
        help="Logging level for stderr (default: WARNING)",
    )


def _add_common(ap: argparse.ArgumentParser) -> None:
    _add_db_arg(ap)
    _add_log_level(ap)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="metin-benzerlik",
        description=(
            "Custom multi-layer text similarity with SQLite. "
            "No third-party similarity/fuzzy libraries."
        ),
    )
    sub = p.add_subparsers(dest="command", required=True)

    pi = sub.add_parser("interactive", help="Prompt for two texts (default workflow)")
    _add_common(pi)
    pi.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print per-layer scores from the row read back",
    )
    pi.set_defaults(func=cmd_interactive)

    pc = sub.add_parser(
        "compare",
        help="Compare two texts from CLI, persist, print DB row",
    )
    _add_common(pc)
    pc.add_argument("--text1", required=True)
    pc.add_argument("--text2", required=True)
    pc.add_argument(
        "--json",
        action="store_true",
        help="Print the last inserted row as JSON",
    )
    pc.add_argument(
        "--no-insert",
        action="store_true",
        help="Compute only; do not write to SQLite (output is not from SELECT)",
    )
    pc.add_argument("-v", "--verbose", action="store_true")
    pc.set_defaults(func=cmd_compare)

    ph = sub.add_parser("history", help="Show recent records")
    _add_common(ph)
    ph.add_argument("-n", "--limit", type=int, default=10)
    ph.set_defaults(func=cmd_history)

    pb = sub.add_parser(
        "batch",
        help="Read JSONL (text1/text2 or metin1/metin2), score, optional INSERT",
    )
    _add_common(pb)
    pb.add_argument(
        "--input",
        required=True,
        help="Input .jsonl path",
    )
    pb.add_argument(
        "--output",
        default="-",
        help="Output .jsonl path (default: stdout)",
    )
    pb.add_argument(
        "--no-insert",
        action="store_true",
        help="Do not persist rows (compute only)",
    )
    pb.add_argument(
        "--skip-errors",
        action="store_true",
        help="Log bad lines and continue; exit 1 if any line failed",
    )
    pb.set_defaults(func=cmd_batch)

    pe = sub.add_parser("export", help="Dump table rows as CSV or JSONL")
    _add_common(pe)
    pe.add_argument(
        "--format",
        choices=["csv", "jsonl"],
        default="csv",
        help="Output format",
    )
    pe.add_argument(
        "--output",
        default="-",
        help="Output path (default: stdout)",
    )
    pe.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Max rows (0 = all)",
    )
    pe.set_defaults(func=cmd_export)

    ps = sub.add_parser("stats", help="Show row count and id range")
    _add_common(ps)
    ps.set_defaults(func=cmd_stats)

    return p


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        argv = ["interactive"]
    if argv[0] in ("-V", "--version"):
        print(_version_string())
        return 0
    parser = build_parser()
    args = parser.parse_args(argv)
    configure_logging(args.log_level)
    func: Callable[[argparse.Namespace], int] = args.func
    try:
        return int(func(args))
    except GirdiHatasi as exc:
        print(str(exc), file=sys.stderr)
        return 2
