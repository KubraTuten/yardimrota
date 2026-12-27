"""Mesafe hesabı: haversine × yol katsayısı, kapalı yollar geçilemez."""
import math

from ..models import Senaryo

YASAK = math.inf


class Harita:
    """Senaryodaki depo ve noktalar arası yol uzunluğu (km)."""

    def __init__(self, senaryo: Senaryo):
        self.konum = {k.id: k.konum for k in [*senaryo.depolar, *senaryo.ihtiyac_noktalari]}
        self.katsayi = senaryo.varsayimlar.get("yol_katsayisi", 1.3)
        self.bosaltma_dk = senaryo.varsayimlar.get("bosaltma_dk", 10)
        self.kapali = {frozenset(c) for c in senaryo.kapali_yollar}

    def km(self, a: str, b: str) -> float:
        if a == b:
            return 0.0
        if frozenset((a, b)) in self.kapali:
            return YASAK
        (e1, b1), (e2, b2) = self.konum[a], self.konum[b]
        f1, f2 = math.radians(e1), math.radians(e2)
        h = (math.sin((f2 - f1) / 2) ** 2
             + math.cos(f1) * math.cos(f2) * math.sin(math.radians(b2 - b1) / 2) ** 2)
        return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h))) * self.katsayi
