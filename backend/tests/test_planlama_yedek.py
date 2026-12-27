"""OR-Tools çözüm bulamazsa devreye giren yedek yöntem (en yakın komşu + 2-opt)."""
import time

import pytest
from conftest import senaryo_uret
from test_planlama_motor import kisitlari_dogrula

from app import planlama
from app.planlama import rota
from app.planlama.mesafe import Harita


@pytest.fixture
def cozucu_bos(monkeypatch):
    monkeypatch.setattr(rota, "_rotala", lambda harita, araclar, *_: [[] for _ in araclar])


def test_cozucu_bos_donerse_sira_yine_bulunur(cozucu_bos):
    s = senaryo_uret(3)
    duraklar = {n.id: 1 for n in s.ihtiyac_noktalari}
    assert sorted(rota.sirala(Harita(s), "D1", 30, duraklar)) == sorted(duraklar)


def test_yedek_sira_kapali_yollarda_butun_duraklara_gider():
    s = senaryo_uret(3, kapali=40)
    sira = rota.yedek_sira(Harita(s), "D1", 30, {n.id: 1 for n in s.ihtiyac_noktalari})
    assert sorted(sira) == sorted(n.id for n in s.ihtiyac_noktalari)


@pytest.mark.parametrize("tohum", [1, 2, 3])
def test_yedek_sira_en_iyiye_yakin(tohum):
    s = senaryo_uret(tohum)
    h = Harita(s)
    duraklar = {"N01": 3, "N06": 2, "N13": 1, "N14": 1, "N07": 2, "N02": 3, "N08": 2}
    en_iyi = rota.sira_maliyeti(h, "D1", 30, duraklar, rota.sirala(h, "D1", 30, duraklar))
    yedek = rota.sira_maliyeti(h, "D1", 30, duraklar, rota.yedek_sira(h, "D1", 30, duraklar))
    assert en_iyi - 1e-6 <= yedek <= en_iyi * 1.25


@pytest.mark.parametrize("ayar", [{}, {"stok_orani": 0.7}, {"kapali": 25}])
def test_cozucu_bos_donerse_plan_yine_uretilir(cozucu_bos, ayar):
    s = senaryo_uret(1, **ayar)
    plan = planlama.plan_uret(s, "optimize")
    kisitlari_dogrula(s, plan)
    assert plan["metrikler"]["kritik_karsilanan_yuzde"] == 100


def test_uzun_rotanin_sirasi_kisa_surede_bulunur():
    """Araç başına çalışır: burada geçen süre, uzun rotalı araç sayısıyla çarpılır (T3, T5)."""
    s = senaryo_uret(1)
    duraklar = {n.id: 1 for n in s.ihtiyac_noktalari}
    basla = time.perf_counter()
    sira = rota.sirala(Harita(s), "D1", 30, duraklar)
    assert time.perf_counter() - basla < 2
    assert sorted(sira) == sorted(duraklar)
