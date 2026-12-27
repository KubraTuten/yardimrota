"""Plan çıktısı (docs/07 biçimi) ve karşılaştırma metrikleri."""
from ..models import Arac, Senaryo
from .mesafe import Harita
from .ortak import EPS, AracPlani, ekle, kg_hesapla


def _tam(x: float) -> float:
    return int(round(x)) if abs(x - round(x)) < EPS else round(x, 3)


def rota_ciktisi(harita: Harita, arac: Arac, duraklar: list[tuple[str, dict]], gecmis: list[dict] = ()) -> dict:
    """Bir aracın rotası, docs/07 biçiminde. `gecmis`: teslim edilmiş, değişmeyecek durak çıktıları."""
    yer, dakika, km, cikti = arac.depo, 0.0, 0.0, []
    for d in gecmis:
        km += (d["varis_dk"] - dakika) * arac.hiz_kmsa / 60
        cikti.append({**d, "sira": len(cikti) + 1})
        dakika, yer = d["varis_dk"] + harita.bosaltma_dk, d["nokta_id"]
    for nokta, yuk in duraklar:
        bacak = harita.km(yer, nokta)
        km += bacak
        varis = dakika + bacak / arac.hiz_kmsa * 60
        cikti.append({"sira": len(cikti) + 1, "nokta_id": nokta, "konum": list(harita.konum[nokta]),
                      "gecilecek_noktalar": [{"id": k, "konum": list(harita.konum[k])}
                                             for k in harita.ara_noktalar(yer, nokta)],
                      "varis_dk": round(varis, 1), "yuk": {m: _tam(v) for m, v in yuk.items()}})
        if (cizgi := harita.yol_cizgisi(yer, nokta)) is not None:  # yalnızca sokak haritasında
            cikti[-1]["yol_cizgisi"] = cizgi
        dakika, yer = varis + harita.bosaltma_dk, nokta
    return {"arac_id": arac.id, "duraklar": cikti, "toplam_km": round(km, 2)}


def plan_ciktisi(senaryo: Senaryo, planlar: list[AracPlani], cozum_suresi_sn: float,
                 harita: Harita | None = None) -> dict:
    """Basit ve optimize plan için ortak çıktı."""
    harita = harita or Harita(senaryo)
    araclar = {a.id: a for a in senaryo.araclar}
    rotalar = [rota_ciktisi(harita, araclar[p.arac_id], p.duraklar) for p in planlar]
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

    def ortalama_dk(grup) -> float:
        sureler = [varis[n.id] for n in grup if n.id in varis]
        return round(sum(sureler) / len(sureler), 1) if sureler else 0.0

    kritikler = [n for n in senaryo.ihtiyac_noktalari if n.oncelik == "kritik"]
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
            "kritik_karsilanan_yuzde": yuzde(kritikler),
            "ortalama_teslim_dk": ortalama_dk(senaryo.ihtiyac_noktalari),
            "kritik_ortalama_teslim_dk": ortalama_dk(kritikler),
            "en_uzun_teslim_dk": round(max(varis.values()), 1) if varis else 0.0,
            "toplam_km": round(sum(r["toplam_km"] for r in rotalar), 1),
            "cozum_suresi_sn": round(cozum_suresi_sn, 2),
        },
    }
