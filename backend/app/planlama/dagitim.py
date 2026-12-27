"""Basit plan (karşılaştırma) ve Aşama 1: öncelik ağırlıklı dağıtım."""
import math

from ..models import Senaryo
from .mesafe import YASAK, Harita
from .ortak import AGIRLIK, EPS, AracPlani, cikar, doldur, kg_hesapla


def basit_plan(senaryo: Senaryo, harita: Harita | None = None) -> list[AracPlani]:
    """Karşılaştırma planı: ilk boşalan araç en yakın karşılanmamış noktaya gider, öncelik yok."""
    harita = harita or Harita(senaryo)
    stok = {d.id: dict(d.stok) for d in senaryo.depolar}
    kalan = {n.id: dict(n.talep) for n in senaryo.ihtiyac_noktalari}
    planlar = {a.id: AracPlani(a.id) for a in senaryo.araclar}
    durum = {a.id: [0.0, a.depo, a.kapasite_kg] for a in senaryo.araclar}  # dakika, yer, boş kg
    araclar = {a.id: a for a in senaryo.araclar}
    aktif = list(araclar)

    while aktif:
        arac_id = min(aktif, key=lambda i: durum[i][0])
        arac = araclar[arac_id]
        dakika, yer, bos_kg = durum[arac_id]
        gidilen = {n for n, _ in planlar[arac_id].duraklar}
        secilen = None
        for nokta in sorted(kalan, key=lambda n: harita.km(yer, n)):
            if nokta in gidilen or harita.km(yer, nokta) == YASAK:
                continue
            yuk = doldur(kalan[nokta], stok[arac.depo], bos_kg, senaryo)
            if yuk:
                secilen = (nokta, yuk)
                break
        if secilen is None:
            aktif.remove(arac_id)
            continue
        nokta, yuk = secilen
        cikar(stok[arac.depo], yuk)
        cikar(kalan[nokta], yuk)
        planlar[arac_id].duraklar.append((nokta, yuk))
        varis = dakika + harita.km(yer, nokta) / arac.hiz_kmsa * 60
        durum[arac_id] = [varis + harita.bosaltma_dk, nokta, bos_kg - kg_hesapla(yuk, senaryo)]
    return list(planlar.values())


def _oran_bul(talepler: list[tuple[int, float]], miktar: float) -> float:
    """min(1, agirlik * r) oranlarıyla dağıtımın `miktar`ı aşmadığı en büyük r."""
    if sum(t for _, t in talepler) <= miktar + EPS:
        return 1.0
    alt, ust = 0.0, 1.0
    for _ in range(50):
        orta = (alt + ust) / 2
        if sum(min(1.0, a * orta) * t for a, t in talepler) <= miktar:
            alt = orta
        else:
            ust = orta
    return alt


def hedef_miktarlar(senaryo: Senaryo) -> dict[str, dict[str, float]]:
    """Önce kritik noktalar, kalan stok yüksek ve normal noktalara ağırlıkla orantılı."""
    noktalar = senaryo.ihtiyac_noktalari
    hedef = {n.id: dict(n.talep) for n in noktalar}
    birim = senaryo.malzemeler

    def paylastir(grup, malzemeler, miktar, agirlik_kg):
        talepler = [(AGIRLIK[n.oncelik], sum(hedef[n.id].get(m, 0) * agirlik_kg(m) for m in malzemeler))
                    for n in grup]
        r = _oran_bul(talepler, max(0.0, miktar))
        for n in grup:
            oran = min(1.0, AGIRLIK[n.oncelik] * r)
            if oran < 1.0:
                for m in malzemeler:
                    if m in hedef[n.id]:
                        hedef[n.id][m] = math.floor(hedef[n.id][m] * oran + EPS)
        return sum(hedef[n.id].get(m, 0) * agirlik_kg(m) for n in grup for m in malzemeler)

    kritik = [n for n in noktalar if n.oncelik == "kritik"]
    diger = [n for n in noktalar if n.oncelik != "kritik"]
    for malzeme in birim:
        stok = sum(d.stok.get(malzeme, 0) for d in senaryo.depolar)
        stok -= paylastir(kritik, [malzeme], stok, lambda m: 1)
        paylastir(diger, [malzeme], stok, lambda m: 1)
    # Aynı kural filonun toplam taşıma kapasitesi için.
    filo_kg = sum(a.kapasite_kg for a in senaryo.araclar)
    filo_kg -= paylastir(kritik, list(birim), filo_kg, birim.get)
    paylastir(diger, list(birim), filo_kg, birim.get)
    return hedef
