from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "metin_benzerlik.db"
TABLE_NAME = "benzerlikler"

MAX_METIN_UZUNLUK = 100_000


@dataclass(frozen=True)
class Agirliklar:
    kelime_ortakligi: float = 0.40
    sira: float = 0.25
    yapisal: float = 0.15
    karakter: float = 0.20

    def validate(self) -> None:
        s = self.kelime_ortakligi + self.sira + self.yapisal + self.karakter
        if abs(s - 1.0) > 1e-9:
            msg = f"Weights must sum to 1.0, got {s}"
            raise ValueError(msg)
