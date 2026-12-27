"""Plan çıktısı (docs/07 biçimi) ve karşılaştırma metrikleri."""
from ..models import Senaryo
from .mesafe import YASAK, Harita
from .ortak import EPS, AracPlani, ekle, kg_hesapla


def _tam(x: float) -> float:
    return int(round(x)) if abs(x - round(x)) < EPS else round(x, 3)


def plan_ciktisi(senaryo: Senaryo, planlar: list[AracPlani], cozum_suresi_sn: float) -> dict:
    """Basit ve optimize plan için ortak çıktı. Rota biçimi docs/07'deki gibidir."""
    harita = Harita(senaryo)
    araclar = {a.id: a for a in senaryo.araclar}
    rotalar = []
    for plan in planlar:
        arac = araclar[plan.arac_id]
        yer, dakika, km = arac.depo, 0.0, 0.0
        duraklar = []
        for sira, (nokta, yuk) in enumerate(plan.duraklar, start=1):
            bacak = harita.km(yer, nokta)
            if bacak == YASAK:  # yalnızca kapanmadan önce geçilmiş yol olabilir
                harita_acik = Harita(senaryo.model_copy(update={"kapali_yollar": []}))
                bacak = harita_acik.km(yer, nokta)
            km += bacak
            varis = dakika + bacak / arac.hiz_kmsa * 60
            duraklar.append({"sira": sira, "nokta_id": nokta, "konum": list(harita.konum[nokta]),
                             "varis_dk": round(varis, 1), "yuk": {m: _tam(v) for m, v in yuk.items()}})
            dakika, yer = varis + harita.bosaltma_dk, nokta
        rotalar.append({"arac_id": arac.id, "duraklar": duraklar, "toplam_km": round(km, 2)})
    return {"araclar": rotalar, **ozet(senaryo, rotalar, cozum_suresi_sn)}


def ozet(senaryo: Senaryo, rotalar: list[dict], cozum_suresi_sn: float) -> dict:
    """Metrikler. Talep yüzdesi kg üzerindendir; teslim süresi, malzeme alan noktanın
    son teslimatının varışıdır (hiç malzeme alamayan nokta süre ortalamasına girmez)."""
    verilen: dict[str, dict] = {n.id: {} for n in senaryo.ihtiyac_noktalari}
    varis: dict[str, float] = {}
    for rota in rotalar:
        for d in rota["duraklar"]:
            ekle(verilen[d["nokta_id"]], d["yuk"])
            varis[d["nokta_id"]] = max(varis.get(d["nokta_id"], 0), d["varis_dk"])

    def yuzde(grup) -> float:
        talep = sum(kg_hesapla(n.talep, senaryo) for n in grup)
        karsilanan = sum(min(verilen[n.id].get(m, 0), v) * senaryo.malzemeler[m]
                         for n in grup for m, v in n.talep.items())
        return round(100 * karsilanan / talep, 1) if talep > EPS else 100.0

    karsilanmayan = []
    for n in senaryo.ihtiyac_noktalari:
        eksik = {m: _tam(v - verilen[n.id].get(m, 0)) for m, v in n.talep.items()
                 if v - verilen[n.id].get(m, 0) > EPS}
        if eksik:
            karsilanmayan.append({"nokta_id": n.id, "oncelik": n.oncelik, "eksik": eksik})
    return {
        "karsilanmayan": karsilanmayan,
        "metrikler": {
            "karsilanan_talep_yuzde": yuzde(senaryo.ihtiyac_noktalari),
            "kritik_karsilanan_yuzde": yuzde([n for n in senaryo.ihtiyac_noktalari if n.oncelik == "kritik"]),
            "ortalama_teslim_dk": round(sum(varis.values()) / len(varis), 1) if varis else 0.0,
            "en_uzun_teslim_dk": round(max(varis.values()), 1) if varis else 0.0,
            "toplam_km": round(sum(r["toplam_km"] for r in rotalar), 1),
            "cozum_suresi_sn": round(cozum_suresi_sn, 2),
        },
    }
