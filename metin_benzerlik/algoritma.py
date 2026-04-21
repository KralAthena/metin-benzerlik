from __future__ import annotations

from dataclasses import dataclass

from metin_benzerlik.config import Agirliklar
from metin_benzerlik.signals import (
    karakter_benzerligi_hesapla,
    kelime_listesi,
    kelime_ortakligi_hesapla,
    metin_temizle,
    sira_benzerligi_hesapla,
    yapisal_benzerlik_hesapla,
)

__all__ = [
    "BenzerlikSonucu",
    "hesapla",
    "karakter_benzerligi_hesapla",
    "kelime_listesi",
    "kelime_ortakligi_hesapla",
    "metin_temizle",
    "ozgun_benzerlik_hesapla",
    "sira_benzerligi_hesapla",
    "yapisal_benzerlik_hesapla",
]


@dataclass(frozen=True)
class BenzerlikSonucu:
    yuzde: float
    kelime_ortakligi: float
    sira: float
    yapisal: float
    karakter: float

    def as_dict(self) -> dict[str, float]:
        return {
            "yuzde": self.yuzde,
            "kelime_ortakligi": self.kelime_ortakligi,
            "sira": self.sira,
            "yapisal": self.yapisal,
            "karakter": self.karakter,
        }


def hesapla(
    metin1: str,
    metin2: str,
    agirliklar: Agirliklar | None = None,
) -> BenzerlikSonucu:
    ag = agirliklar or Agirliklar()
    ag.validate()

    ko = kelime_ortakligi_hesapla(metin1, metin2)
    ks = sira_benzerligi_hesapla(metin1, metin2)
    ky = yapisal_benzerlik_hesapla(metin1, metin2)
    kk = karakter_benzerligi_hesapla(metin1, metin2)

    genel = ko * ag.kelime_ortakligi + ks * ag.sira + ky * ag.yapisal + kk * ag.karakter
    yuzde = genel * 100.0
    if yuzde < 0.0:
        yuzde = 0.0
    if yuzde > 100.0:
        yuzde = 100.0

    return BenzerlikSonucu(
        yuzde=round(yuzde, 2),
        kelime_ortakligi=ko,
        sira=ks,
        yapisal=ky,
        karakter=kk,
    )


def ozgun_benzerlik_hesapla(metin1: str, metin2: str) -> float:
    return hesapla(metin1, metin2).yuzde
