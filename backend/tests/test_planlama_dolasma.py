"""Kapalı yolun etrafından, başka bir nokta üzerinden dolaşma."""
import pytest

from app import planlama
from app.models import Senaryo
from app.planlama.mesafe import YASAK, Harita


def kucuk_senaryo(kapali=()):
    """D1 ile üç nokta; talepler tek araca sığar."""
    konumlar = {"N01": (38.70, 39.22), "N02": (38.67, 39.25), "N03": (38.64, 39.22)}
    return Senaryo(id="k", ad="Küçük", malzemeler={"su_l": 1},
                   depolar=[{"id": "D1", "ad": "Depo", "konum": (38.67, 39.22), "stok": {"su_l": 300}}],
                   ihtiyac_noktalari=[{"id": n, "ad": n, "konum": k, "kisi": 10, "oncelik": "kritik",
                                       "talep": {"su_l": 100}} for n, k in konumlar.items()],
                   araclar=[{"id": "A1", "depo": "D1", "kapasite_kg": 300, "hiz_kmsa": 30}],
                   kapali_yollar=list(kapali), varsayimlar={"yol_katsayisi": 1.3, "bosaltma_dk": 10})


def test_kapali_yolda_en_kisa_dolasma_bulunur():
    acik = Harita(kucuk_senaryo())
    kapali = Harita(kucuk_senaryo([("N02", "N01")]))
    assert kapali.km("N01", "N02") == pytest.approx(acik.km("N01", "D1") + acik.km("D1", "N02"))
    assert kapali.km("N01", "D1") == acik.km("N01", "D1")


def test_butun_yollari_kapali_noktaya_ulasilamaz():
    h = Harita(kucuk_senaryo([("N01", k) for k in ("D1", "N02", "N03")]))
    assert h.km("D1", "N01") == h.km("N01", "N02") == YASAK


def yuklu_plan(s):
    """D1 -> N02 -> N01 -> N03 sırasıyla hazır plan."""
    from app.planlama.metrikler import plan_ciktisi
    from app.planlama.ortak import AracPlani
    return plan_ciktisi(s, [AracPlani("A1", [(n, {"su_l": 100}) for n in ("N02", "N01", "N03")])], 0)


def test_yolda_kalan_arac_dolasarak_devam_eder():
    s = kucuk_senaryo([("N02", "N03")])
    plan = yuklu_plan(s)
    ilk = plan["araclar"][0]["duraklar"][0]
    s.kapali_yollar.append(("N02", "N01"))
    assert planlama.yeniden_planla(s, plan, "N02", "N01", {("A1", "N02")}) == ["A1"]
    rota = plan["araclar"][0]
    assert rota["duraklar"][0] == ilk  # teslim edilen durağın varışı değişmez
    assert {d["nokta_id"] for d in rota["duraklar"]} == {"N01", "N02", "N03"}
    assert plan["karsilanmayan"] == []


def test_dolasma_yolu_kapaninca_da_arac_etkilenir():
    s = kucuk_senaryo([("N02", "N01")])
    plan = yuklu_plan(s)  # N02 -> N01 bacağı D1 üzerinden dolaşıyor
    s.kapali_yollar.append(("N01", "D1"))
    assert planlama.yeniden_planla(s, plan, "D1", "N01", {("A1", "N02")}) == ["A1"]


def test_gecilmis_yolun_kapanmasi_rotayi_degistirmez():
    s = kucuk_senaryo()
    plan = yuklu_plan(s)
    once = [dict(r) for r in plan["araclar"]]
    s.kapali_yollar.append(("D1", "N02"))
    assert planlama.yeniden_planla(s, plan, "D1", "N02", {("A1", "N02")}) == []
    assert plan["araclar"] == once


def test_ayni_yol_ikinci_kez_bildirilince_rota_degismez():
    s = kucuk_senaryo([("N02", "N03")])
    plan = yuklu_plan(s)
    s.kapali_yollar.append(("N02", "N01"))
    planlama.yeniden_planla(s, plan, "N02", "N01", {("A1", "N02")})
    assert planlama.yeniden_planla(s, plan, "N01", "N02", {("A1", "N02")}) == []
