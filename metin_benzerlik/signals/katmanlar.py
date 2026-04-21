from __future__ import annotations

from metin_benzerlik.signals.temizleme import kelime_listesi, metin_temizle


def kelime_ortakligi_hesapla(metin1: str, metin2: str) -> float:
    kelimeler1 = kelime_listesi(metin1)
    kelimeler2 = kelime_listesi(metin2)

    kume1: dict[str, bool] = {w: True for w in kelimeler1}
    kume2: dict[str, bool] = {w: True for w in kelimeler2}

    ortak_sayisi = sum(1 for w in kume1 if w in kume2)

    birlesim: dict[str, bool] = {}
    for w in kume1:
        birlesim[w] = True
    for w in kume2:
        birlesim[w] = True
    birlesim_boyutu = len(birlesim)

    if birlesim_boyutu == 0:
        return 1.0
    return ortak_sayisi / birlesim_boyutu


def sira_benzerligi_hesapla(metin1: str, metin2: str) -> float:
    liste1 = kelime_listesi(metin1)
    liste2 = kelime_listesi(metin2)

    indeks1: dict[str, int] = {}
    for i, w in enumerate(liste1):
        if w not in indeks1:
            indeks1[w] = i
    indeks2: dict[str, int] = {}
    for i, w in enumerate(liste2):
        if w not in indeks2:
            indeks2[w] = i

    toplam_katki = 0.0
    ortak_adet = 0
    for w, i1 in indeks1.items():
        if w not in indeks2:
            continue
        i2 = indeks2[w]
        fark = i1 - i2 if i1 >= i2 else i2 - i1
        toplam_katki += 1.0 / (1.0 + float(fark))
        ortak_adet += 1

    if ortak_adet == 0:
        return 0.0
    return toplam_katki / float(ortak_adet)


def _oran_min_max(a: float, b: float) -> float:
    if a == 0.0 and b == 0.0:
        return 1.0
    if a == 0.0 or b == 0.0:
        return 0.0
    kucuk, buyuk = (a, b) if a < b else (b, a)
    return kucuk / buyuk


def yapisal_benzerlik_hesapla(metin1: str, metin2: str) -> float:
    liste1 = kelime_listesi(metin1)
    liste2 = kelime_listesi(metin2)
    n1, n2 = len(liste1), len(liste2)
    kelime_sayisi_skoru = _oran_min_max(float(n1), float(n2))

    def ortalama_uzunluk(lst: list[str]) -> float:
        if not lst:
            return 0.0
        return sum(len(w) for w in lst) / float(len(lst))

    u1 = ortalama_uzunluk(liste1)
    u2 = ortalama_uzunluk(liste2)
    if u1 == 0.0 and u2 == 0.0:
        uzunluk_skoru = 1.0
    else:
        uzunluk_skoru = _oran_min_max(u1, u2)

    return (kelime_sayisi_skoru + uzunluk_skoru) / 2.0


def karakter_benzerligi_hesapla(metin1: str, metin2: str) -> float:
    t1 = metin_temizle(metin1)
    t2 = metin_temizle(metin2)
    len1, len2 = len(t1), len(t2)
    min_len = len1 if len1 < len2 else len2
    max_len = len2 if len1 < len2 else len1

    if max_len == 0:
        return 1.0

    eslesme = sum(1 for i in range(min_len) if t1[i] == t2[i])
    return eslesme / float(max_len)
