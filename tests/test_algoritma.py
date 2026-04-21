import pytest
from metin_benzerlik.algoritma import hesapla, metin_temizle
from metin_benzerlik.config import Agirliklar


def test_metin_temizle_removes_punctuation_and_lowercases():
    assert metin_temizle("Hello, WORLD!") == "hello world"


def test_identical_texts_score_100():
    s = hesapla("merhaba dünya", "merhaba dünya")
    assert s.yuzde == 100.0


def test_unrelated_texts_low_score():
    s = hesapla("aaa bbb ccc", "xxx yyy zzz")
    assert s.yuzde < 50.0


def test_custom_weights_must_sum_to_one():
    bad = Agirliklar(
        kelime_ortakligi=0.55,
        sira=0.25,
        yapisal=0.15,
        karakter=0.20,
    )
    with pytest.raises(ValueError):
        hesapla("a", "b", agirliklar=bad)


def test_score_clamped_0_100():
    s = hesapla("", "")
    assert 0.0 <= s.yuzde <= 100.0


def test_punctuation_only_stays_in_valid_range():
    s = hesapla("...", "!!!")
    assert 0.0 <= s.yuzde <= 100.0


def test_one_side_empty_stays_in_valid_range():
    s = hesapla("onlyhere", "")
    assert 0.0 <= s.yuzde <= 100.0


def test_long_single_word():
    w = "x" * 500
    s = hesapla(w, w)
    assert s.yuzde == 100.0
