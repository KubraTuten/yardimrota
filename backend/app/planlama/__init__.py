"""Planlama motoru (İP-3a, sorumlu: Rümeysa). Tasarım: docs/05-teknik-tasarim.md

Aşama 1 (dağıtım): öncelik kuralıyla her noktaya gidecek miktar belirlenir.
Aşama 2 (rota): OR-Tools, depo stokları ve araç kapasiteleri içinde hangi aracın (dolayısıyla
hangi deponun) hangi noktaya hangi sırayla gideceğini birlikte çözer.

Kabuller:
- Her araç tek sefer yapar; son duraktan depoya dönüş süreye ve km'ye katılmaz.
- Varış süresi = yol + önceki duraklardaki boşaltma süreleri.
- Kapalı yol çifti art arda gidilemez; araç başka bir durak üzerinden geçebilir.
"""
import time

from ..models import Senaryo
from .dagitim import basit_plan
from .mesafe import Harita
from .metrikler import plan_ciktisi
from .ortak import AGIRLIK, AracPlani
from .rota import optimize_plan, sirala

__all__ = ["plan_uret", "yeniden_planla"]


def plan_uret(senaryo: Senaryo, yontem: str) -> dict:
    basla = time.perf_counter()
    planlar = basit_plan(senaryo) if yontem == "basit" else optimize_plan(senaryo)
    return plan_ciktisi(senaryo, planlar, time.perf_counter() - basla)


def yeniden_planla(senaryo: Senaryo, plan: dict, a: str, b: str,
                   teslim_edilen: set[tuple[str, str]]) -> list[str]:
    """a-b yolu kapandı: kalan rotası bu yolu kullanan araçların durak sırasını günceller.

    `teslim_edilen`: (arac_id, nokta_id) çiftleri. Teslim edilen duraklar değişmez.
    Araç yüklü olduğu için yükler araçlar arasında taşınmaz; erişilemeyen durak rotadan çıkar ve
    `karsilanmayan` listesinde görünür. `plan` yerinde değişir, değişen araçlar döner.
    """
    basla = time.perf_counter()
    harita = Harita(senaryo)
    araclar = {x.id: x for x in senaryo.araclar}
    oncelik = {n.id: AGIRLIK[n.oncelik] for n in senaryo.ihtiyac_noktalari}
    yeni_planlar, degisen = [], []
    for rota in plan["araclar"]:
        arac = araclar[rota["arac_id"]]
        duraklar = [(d["nokta_id"], d["yuk"]) for d in rota["duraklar"]]
        gecmis = [d for d in duraklar if (arac.id, d[0]) in teslim_edilen]
        kalan = [d for d in duraklar if (arac.id, d[0]) not in teslim_edilen]
        yer = gecmis[-1][0] if gecmis else arac.depo
        yol = [yer] + [n for n, _ in kalan]
        if any({x, y} == {a, b} for x, y in zip(yol, yol[1:])):
            yukler = dict(kalan)
            sira = sirala(harita, yer, arac.hiz_kmsa, {n: oncelik[n] for n in yukler})
            kalan = [(n, yukler[n]) for n in sira]
            duraklar = gecmis + kalan
            degisen.append(arac.id)
        yeni_planlar.append(AracPlani(arac.id, duraklar))
    if degisen:
        plan.update(plan_ciktisi(senaryo, yeni_planlar, time.perf_counter() - basla))
    return degisen
