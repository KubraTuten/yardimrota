"""Mesafe hesabı: haversine × yol katsayısı. Kapalı yolun etrafından en kısa yoldan dolaşılır."""
import math

from ..models import Senaryo
from .ortak import EPS

YASAK = math.inf


def kus_ucusu_km(k1, k2) -> float:
    """Haversine: iki [enlem, boylam] konumu arasındaki uzaklık."""
    (e1, b1), (e2, b2) = k1, k2
    f1, f2 = math.radians(e1), math.radians(e2)
    h = (math.sin((f2 - f1) / 2) ** 2
         + math.cos(f1) * math.cos(f2) * math.sin(math.radians(b2 - b1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


class Harita:
    """Depo ve noktalar arası en kısa mesafe (km). Hiç açık yol yoksa YASAK."""

    def __init__(self, senaryo: Senaryo):
        self.konum = {k.id: k.konum for k in [*senaryo.depolar, *senaryo.ihtiyac_noktalari]}
        self.katsayi = senaryo.varsayimlar.get("yol_katsayisi", 1.3)
        self.bosaltma_dk = senaryo.varsayimlar.get("bosaltma_dk", 10)
        kapali = {frozenset(c) for c in senaryo.kapali_yollar}
        self._km = {a: {b: YASAK if frozenset((a, b)) in kapali and a != b else self._dogrudan(a, b)
                        for b in self.konum} for a in self.konum}
        self._ara: dict[tuple[str, str], list[str]] = {}  # yalnızca dolaşılan bacaklar
        if kapali:
            self._dolasmalari_ekle()

    def km(self, a: str, b: str) -> float:
        return self._km[a][b]

    def ara_noktalar(self, a: str, b: str) -> list[str]:
        """a'dan b'ye giderken üzerinden geçilen nokta ve depolar, uçlar hariç. Doğrudan gidiliyorsa boş."""
        return list(self._ara.get((a, b), ()))

    def yol_cizgisi(self, a: str, b: str) -> list | None:
        """Sokak sokak izlenen yol. Kuş uçuşu hesapta yoktur, bkz. sokak.py."""
        return None

    def _dogrudan(self, a: str, b: str) -> float:
        return kus_ucusu_km(self.konum[a], self.konum[b]) * self.katsayi

    def _dolasmalari_ekle(self) -> None:
        """Floyd-Warshall: araç başka bir nokta veya depo üzerinden geçebilir."""
        for ara in self._km:
            aradan = self._km[ara]
            for a, satir in self._km.items():
                ilk = satir[ara]
                if ilk == YASAK:
                    continue
                for b, ikinci in aradan.items():
                    if ilk + ikinci < satir[b] - EPS:  # yuvarlama farkı dolaşma sayılmasın
                        satir[b] = ilk + ikinci
                        self._ara[a, b] = [*self.ara_noktalar(a, ara), ara, *self.ara_noktalar(ara, b)]
