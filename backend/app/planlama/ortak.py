"""Planlama aşamalarının paylaştığı sabitler ve yük hesapları."""
import math
from dataclasses import dataclass, field

from ..models import Senaryo

AGIRLIK = {"kritik": 3, "yuksek": 2, "normal": 1}
EPS = 1e-6


@dataclass
class AracPlani:
    arac_id: str
    # Durak sırası ve yükleri: [(nokta_id, {malzeme: miktar})]
    duraklar: list[tuple[str, dict[str, float]]] = field(default_factory=list)


def kg_hesapla(yuk: dict[str, float], senaryo: Senaryo) -> float:
    return sum(m * senaryo.malzemeler[k] for k, m in yuk.items())


def doldur(istenen: dict, stok: dict, kapasite_kg: float, senaryo: Senaryo) -> dict[str, float]:
    """İstenen malzemeden stok ve kapasitenin izin verdiği kadarını alır; bölünen miktar tam sayıdır."""
    yuk = {}
    for malzeme, miktar in istenen.items():
        birim = senaryo.malzemeler[malzeme]
        ust = min(stok.get(malzeme, 0), (kapasite_kg + EPS) / birim)
        al = miktar if miktar <= ust + EPS else math.floor(ust + EPS)
        if al > EPS:
            yuk[malzeme] = al
            kapasite_kg -= al * birim
    return yuk


def cikar(kaynak: dict, yuk: dict) -> None:
    for malzeme, miktar in yuk.items():
        kaynak[malzeme] = max(0.0, kaynak[malzeme] - miktar)


def ekle(hedef: dict, yuk: dict) -> None:
    for malzeme, miktar in yuk.items():
        hedef[malzeme] = hedef.get(malzeme, 0) + miktar
