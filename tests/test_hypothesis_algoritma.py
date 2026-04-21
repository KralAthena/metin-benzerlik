from hypothesis import assume, given
from hypothesis import strategies as st
from metin_benzerlik.algoritma import hesapla
from metin_benzerlik.signals import kelime_listesi


@given(st.text(max_size=400))
def test_self_similarity_is_100(t: str) -> None:
    assume(len(kelime_listesi(t)) > 0)
    s = hesapla(t, t)
    assert s.yuzde == 100.0


@given(st.text(max_size=200), st.text(max_size=200))
def test_score_always_in_range(a: str, b: str) -> None:
    s = hesapla(a, b)
    assert 0.0 <= s.yuzde <= 100.0
