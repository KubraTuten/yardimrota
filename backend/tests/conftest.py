"""Ortak test araçları. Buradaki S1–S3 benzeri senaryolar yalnızca test içindir;
resmî senaryolar data/senaryolar/ altındadır."""
import random

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Senaryo


@pytest.fixture(autouse=True)
def gecici_db(tmp_path, monkeypatch):
    monkeypatch.setenv("YARDIMROTA_DB", str(tmp_path / "test.db"))


@pytest.fixture
def istemci():
    return TestClient(app)


def senaryo_uret(tohum: int = 1, stok_orani: float = 1.1, kapali: int = 0) -> Senaryo:
    """3 depo, 20 nokta, 5 araç; talepler data/README.md varsayımlarıyla nüfustan üretilir."""
    r = random.Random(tohum)

    def konum():
        return (38.67 + r.uniform(-0.07, 0.07), 39.22 + r.uniform(-0.09, 0.09))

    noktalar = []
    for i in range(1, 21):
        kisi = r.randrange(40, 200, 20)
        noktalar.append({
            "id": f"N{i:02d}", "ad": f"Nokta {i}", "konum": konum(), "kisi": kisi,
            "oncelik": "kritik" if i <= 5 else "yuksek" if i <= 12 else "normal",
            "talep": {"su_l": 3 * kisi, "gida_koli": kisi // 5, "battaniye": kisi, "ilac_kiti": kisi // 20}})
    toplam = {m: sum(n["talep"][m] for n in noktalar) for m in noktalar[0]["talep"]}
    depolar = [{"id": f"D{i}", "ad": f"Depo {i}", "konum": konum(),
                "stok": {m: int(t * stok_orani * pay) for m, t in toplam.items()}}
               for i, pay in ((1, 0.4), (2, 0.4), (3, 0.2))]
    toplam_kg = toplam["su_l"] + 5 * toplam["gida_koli"] + 2 * toplam["battaniye"] + toplam["ilac_kiti"]
    araclar = [{"id": f"A{i}", "depo": d, "kapasite_kg": round(toplam_kg * 1.2 / 5), "hiz_kmsa": 30}
               for i, d in enumerate(["D1", "D1", "D2", "D2", "D3"], start=1)]
    idler = [n["id"] for n in noktalar]
    return Senaryo(id=f"t{tohum}", ad="Test senaryosu",
                   malzemeler={"su_l": 1, "gida_koli": 5, "battaniye": 2, "ilac_kiti": 1},
                   depolar=depolar, ihtiyac_noktalari=noktalar, araclar=araclar,
                   kapali_yollar=[tuple(r.sample(idler, 2)) for _ in range(kapali)],
                   varsayimlar={"yol_katsayisi": 1.3, "bosaltma_dk": 10})
