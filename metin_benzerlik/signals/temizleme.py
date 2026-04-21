from __future__ import annotations

import string


def metin_temizle(metin: str | None) -> str:
    if metin is None:
        return ""
    kucuk = metin.lower()
    out: list[str] = []
    for ch in kucuk:
        if ch in string.punctuation:
            continue
        out.append(ch)
    return "".join(out)


def kelime_listesi(metin: str) -> list[str]:
    temiz = metin_temizle(metin)
    return [p for p in temiz.split() if p != ""]
