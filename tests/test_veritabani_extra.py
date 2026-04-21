import tempfile
from pathlib import Path

from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.veritabani import BenzerlikRepository


def test_insert_many_and_stats_and_fetch_by_id():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "m.db"
        repo = BenzerlikRepository(db)
        repo.init_schema()
        s1 = hesapla("a", "a")
        s2 = hesapla("b", "b")
        ids = repo.insert_many([("a", "a", s1), ("b", "b", s2)])
        assert ids == [1, 2]
        st = repo.stats()
        assert st.kayit_sayisi == 2
        assert st.min_id == 1
        assert st.max_id == 2
        row = repo.fetch_by_id(2)
        assert row is not None
        assert row.metin1 == "b"
        all_rows = repo.fetch_all(0)
        assert len(all_rows) == 2
        assert all_rows[0].id == 1


def test_count_zero():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "e.db"
        repo = BenzerlikRepository(db)
        repo.init_schema()
        assert repo.count() == 0
