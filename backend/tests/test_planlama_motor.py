import itertools

import pytest
from conftest import senaryo_uret

from app import planlama
from app.planlama import rota as rota_modulu
from app.planlama.mesafe import Harita
from app.planlama.rota import sirala


@pytest.fixture(autouse=True)
def kisa_cozum(monkeypatch):
    monkeypatch.setattr(rota_modulu, "COZUCU_SURESI_SN", 1.0)


def en_kisa_km(senaryo, basla):
    """Motordan bağımsız kontrol: yalnızca açık yollarla en kısa mesafeler (Bellman-Ford)."""
    acik = Harita(senaryo.model_copy(update={"kapali_yollar": []}))
    kapali = {frozenset(c) for c in senaryo.kapali_yollar}
    uzaklik = {k: float("inf") for k in acik.konum} | {basla: 0.0}
    for _ in uzaklik:
        for a, b in itertools.permutations(uzaklik, 2):
            if frozenset((a, b)) not in kapali:
                uzaklik[b] = min(uzaklik[b], uzaklik[a] + acik.km(a, b))
    return uzaklik


def kisitlari_dogrula(senaryo, plan):
    """Stok, kapasite, talep ve kapalı yol kısıtlarını çıktıdan bağımsız olarak kontrol eder."""
    araclar = {a.id: a for a in senaryo.araclar}
    stok = {d.id: dict(d.stok) for d in senaryo.depolar}
    talep = {n.id: dict(n.talep) for n in senaryo.ihtiyac_noktalari}
    for rota in plan["araclar"]:
        arac = araclar[rota["arac_id"]]
        yol = [arac.depo] + [d["nokta_id"] for d in rota["duraklar"]]
        assert len(set(yol)) == len(yol)
        km = sum(en_kisa_km(senaryo, a)[b] for a, b in zip(yol, yol[1:]))
        assert rota["toplam_km"] == pytest.approx(km, abs=0.2)
        kg = 0
        for d in rota["duraklar"]:
            for m, v in d["yuk"].items():
                kg += v * senaryo.malzemeler[m]
                stok[arac.depo][m] -= v
                talep[d["nokta_id"]][m] -= v
        assert kg <= arac.kapasite_kg + 1e-3
    assert min(v for s in [*stok.values(), *talep.values()] for v in s.values()) >= -1e-3


@pytest.mark.parametrize("yontem", ["basit", "optimize"])
@pytest.mark.parametrize("ayar", [{}, {"stok_orani": 0.7}, {"kapali": 25}])
def test_kisitlar_saglanir(yontem, ayar):
    for tohum in (1, 2):
        s = senaryo_uret(tohum, **ayar)
        kisitlari_dogrula(s, planlama.plan_uret(s, yontem))


def test_stok_yeterse_talep_karsilanir():
    m = planlama.plan_uret(senaryo_uret(1), "optimize")["metrikler"]
    assert m["karsilanan_talep_yuzde"] >= 90


def test_stok_kitliginda_kritik_noktalar_tam_karsilanir():
    m = planlama.plan_uret(senaryo_uret(1, stok_orani=0.7), "optimize")["metrikler"]
    assert m["kritik_karsilanan_yuzde"] == 100


@pytest.mark.parametrize("yontem", ["basit", "optimize"])
def test_kritik_ortalama_yalnizca_malzeme_alan_kritik_noktalardan(yontem):
    s = senaryo_uret(2, stok_orani=0.7)
    plan = planlama.plan_uret(s, yontem)
    kritik = {n.id for n in s.ihtiyac_noktalari if n.oncelik == "kritik"}
    son = {}
    for rota in plan["araclar"]:
        for d in rota["duraklar"]:
            if d["nokta_id"] in kritik:
                son[d["nokta_id"]] = max(son.get(d["nokta_id"], 0), d["varis_dk"])
    assert plan["metrikler"]["kritik_ortalama_teslim_dk"] == pytest.approx(sum(son.values()) / len(son), abs=0.06)


def test_kritik_nokta_yoksa_ortalamasi_sifir():
    s = senaryo_uret(1)
    for n in s.ihtiyac_noktalari:
        n.oncelik = "normal"
    m = planlama.plan_uret(s, "basit")["metrikler"]
    assert m["kritik_ortalama_teslim_dk"] == 0 < m["ortalama_teslim_dk"]


def test_araca_sigmayan_talep_bolunur():
    s = senaryo_uret(1)
    for a in s.araclar:
        a.kapasite_kg = 400
    plan = planlama.plan_uret(s, "optimize")
    kisitlari_dogrula(s, plan)
    assert plan["metrikler"]["karsilanan_talep_yuzde"] > 0


def test_erisilemeyen_nokta_raporlanir():
    s = senaryo_uret(1)
    s.kapali_yollar = [("N01", k.id) for k in [*s.depolar, *s.ihtiyac_noktalari] if k.id != "N01"]
    plan = planlama.plan_uret(s, "optimize")
    kisitlari_dogrula(s, plan)
    assert "N01" in [k["nokta_id"] for k in plan["karsilanmayan"]]


def test_aracsiz_senaryo():
    s = senaryo_uret(1)
    s.araclar = []
    for yontem in ("basit", "optimize"):
        assert planlama.plan_uret(s, yontem)["metrikler"]["karsilanan_talep_yuzde"] == 0


def test_sirala_en_iyi_sirayi_bulur():
    s = senaryo_uret(3)
    h = Harita(s)
    duraklar = {"N01": 3, "N06": 2, "N13": 1, "N14": 1, "N07": 2}

    def maliyet(sira):
        dakika, yer, toplam = 0, "D1", 0
        for n in sira:
            varis = dakika + h.km(yer, n) * 2
            toplam += duraklar[n] * varis
            dakika, yer = varis + 10, n
        return toplam

    bulunan = sirala(h, "D1", 30, duraklar)
    assert maliyet(bulunan) == pytest.approx(min(map(maliyet, itertools.permutations(duraklar))))


def test_sirala_cok_durakta_da_calisir():
    s = senaryo_uret(3)
    duraklar = {n.id: 1 for n in s.ihtiyac_noktalari}
    assert sorted(sirala(Harita(s), "D1", 30, duraklar)) == sorted(duraklar)


def test_yeniden_planlama_teslim_edileni_korur():
    s = senaryo_uret(1)
    plan = planlama.plan_uret(s, "optimize")
    rota = max(plan["araclar"], key=lambda r: len(r["duraklar"]))
    once = [d["nokta_id"] for d in rota["duraklar"]]
    a, b = once[1], once[2]
    s.kapali_yollar.append((a, b))
    assert planlama.yeniden_planla(s, plan, b, a, {(rota["arac_id"], once[0])}) == [rota["arac_id"]]
    kisitlari_dogrula(s, plan)
    sonra = next(r for r in plan["araclar"] if r["arac_id"] == rota["arac_id"])
    assert sonra["duraklar"][0]["nokta_id"] == once[0]
