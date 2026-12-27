"""Rapordaki "Daha büyük senaryolar" ölçümü. Test değildir, pytest çalıştırmaz.

cd backend && python tests/olcum_buyuk_senaryo.py 50 5 --tohum 1
Kıtlık için: --stok 0.7 veya --kapasite 0.8 (toplam talebe oran)
"""
import argparse
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import planlama  # noqa: E402
from app.models import Senaryo  # noqa: E402


def buyuk_senaryo(nokta: int, arac: int, tohum: int, stok: float, kapasite: float) -> Senaryo:
    """3 depo; noktaların %25'i kritik, %35'i yüksek öncelikli; nokta sayısının dörtte biri kadar yol kapalı."""
    r = random.Random(tohum)

    def konum():
        return (38.67 + r.uniform(-0.07, 0.07), 39.22 + r.uniform(-0.09, 0.09))

    noktalar = []
    for i in range(1, nokta + 1):
        kisi = r.randrange(40, 200, 20)
        noktalar.append({
            "id": f"N{i:03d}", "ad": f"Nokta {i}", "konum": konum(), "kisi": kisi,
            "oncelik": "kritik" if i <= nokta * 0.25 else "yuksek" if i <= nokta * 0.6 else "normal",
            "talep": {"su_l": 3 * kisi, "gida_koli": kisi // 5, "battaniye": kisi, "ilac_kiti": kisi // 20}})
    toplam = {m: sum(n["talep"][m] for n in noktalar) for m in noktalar[0]["talep"]}
    depolar = [{"id": f"D{i}", "ad": f"Depo {i}", "konum": konum(),
                "stok": {m: int(t * stok * pay) for m, t in toplam.items()}}
               for i, pay in ((1, 0.4), (2, 0.4), (3, 0.2))]
    toplam_kg = toplam["su_l"] + 5 * toplam["gida_koli"] + 2 * toplam["battaniye"] + toplam["ilac_kiti"]
    araclar = [{"id": f"A{i + 1}", "depo": ["D1", "D1", "D2", "D2", "D3"][i % 5],
                "kapasite_kg": round(toplam_kg * kapasite / arac), "hiz_kmsa": 30} for i in range(arac)]
    idler = [n["id"] for n in noktalar]
    return Senaryo(id=f"b{tohum}", ad="Büyük senaryo",
                   malzemeler={"su_l": 1, "gida_koli": 5, "battaniye": 2, "ilac_kiti": 1},
                   depolar=depolar, ihtiyac_noktalari=noktalar, araclar=araclar,
                   kapali_yollar=[tuple(r.sample(idler, 2)) for _ in range(nokta // 4)],
                   varsayimlar={"yol_katsayisi": 1.3, "bosaltma_dk": 10})


def kritik_ortalama(senaryo: Senaryo, plan: dict) -> float:
    kritik = {n.id for n in senaryo.ihtiyac_noktalari if n.oncelik == "kritik"}
    varis: dict[str, float] = {}
    for rota in plan["araclar"]:
        for d in rota["duraklar"]:
            if d["nokta_id"] in kritik:
                varis[d["nokta_id"]] = max(varis.get(d["nokta_id"], 0), d["varis_dk"])
    return sum(varis.values()) / len(varis) if varis else 0.0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("nokta", type=int)
    p.add_argument("arac", type=int)
    p.add_argument("--tohum", type=int, default=1)
    p.add_argument("--stok", type=float, default=1.1)
    p.add_argument("--kapasite", type=float, default=1.2)
    a = p.parse_args()
    senaryo = buyuk_senaryo(a.nokta, a.arac, a.tohum, a.stok, a.kapasite)
    for yontem in ("basit", "optimize"):
        basla = time.perf_counter()
        plan = planlama.plan_uret(senaryo, yontem)
        sure, m = time.perf_counter() - basla, plan["metrikler"]
        print(f"{yontem:8} plan {sure:.2f} sn | talep %{m['karsilanan_talep_yuzde']} "
              f"kritik %{m['kritik_karsilanan_yuzde']} | ort {m['ortalama_teslim_dk']} dk "
              f"kritik ort {kritik_ortalama(senaryo, plan):.1f} dk | {m['toplam_km']} km")
    # En uzun rotanın ilk iki durağı arasındaki yol kapanır.
    duraklar = max(plan["araclar"], key=lambda r: len(r["duraklar"]))["duraklar"]
    if len(duraklar) > 1:
        x, y = duraklar[0]["nokta_id"], duraklar[1]["nokta_id"]
        senaryo.kapali_yollar.append((x, y))
        basla = time.perf_counter()
        planlama.yeniden_planla(senaryo, plan, x, y, set())
        print(f"yeniden planlama {time.perf_counter() - basla:.2f} sn")


if __name__ == "__main__":
    main()
