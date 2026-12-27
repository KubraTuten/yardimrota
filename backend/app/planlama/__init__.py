"""Planlama motoru (İP-3a, sorumlu: Rümeysa). Tasarım: docs/05-teknik-tasarim.md

Aşama 1 (dağıtım): öncelik kuralıyla her noktaya gidecek miktar belirlenir.
Aşama 2 (rota): OR-Tools, depo stokları ve araç kapasiteleri içinde hangi aracın (dolayısıyla
hangi deponun) hangi noktaya hangi sırayla gideceğini birlikte çözer.

Kabuller:
- Her araç tek sefer yapar; son duraktan depoya dönüş süreye ve km'ye katılmaz.
- Varış süresi = yol + önceki duraklardaki boşaltma süreleri.
- Kapalı yol kullanılmaz; araç başka bir nokta veya depo üzerinden en kısa yoldan dolaşır.
"""
import time

from ..models import Senaryo
from .dagitim import basit_plan
from .mesafe import Harita
from .metrikler import ozet, plan_ciktisi, rota_ciktisi
from .ortak import AGIRLIK, EPS
from .rota import optimize_plan, sirala
from .sokak import SokakHaritasi

__all__ = ["SokakHaritasi", "plan_uret", "yeniden_planla", "yeniden_planla_sokak"]


def plan_uret(senaryo: Senaryo, yontem: str, harita: Harita | None = None) -> dict:
    """`harita` verilmezse kuş uçuşu × yol katsayısı kullanılır; gerçek sokaklar için SokakHaritasi verilir."""
    basla = time.perf_counter()
    harita = harita or Harita(senaryo)
    planlar = basit_plan(senaryo, harita) if yontem == "basit" else optimize_plan(senaryo, harita)
    return plan_ciktisi(senaryo, planlar, time.perf_counter() - basla, harita)


def yeniden_planla(senaryo: Senaryo, plan: dict, a: str, b: str,
                   teslim_edilen: set[tuple[str, str]]) -> list[str]:
    """a-b yolu kapandı: kalan rotası bundan etkilenen araçların durak sırasını günceller.

    `teslim_edilen`: (arac_id, nokta_id) çiftleri. Teslim edilen duraklar değişmez.
    Araç yüklü olduğu için yükler araçlar arasında taşınmaz; hiçbir yoldan ulaşılamayan durak rotadan
    çıkar ve `karsilanmayan` listesinde görünür. `plan` yerinde değişir, rotası değişen araçlar döner.
    """
    basla = time.perf_counter()
    harita = Harita(senaryo)
    onceki = Harita(senaryo.model_copy(
        update={"kapali_yollar": [c for c in senaryo.kapali_yollar if set(c) != {a, b}]}))
    return _rotalari_guncelle(senaryo, plan, onceki, harita, teslim_edilen, basla)


def yeniden_planla_sokak(senaryo: Senaryo, plan: dict, onceki_kapali: list, yeni_kapali: list,
                         teslim_edilen: set[tuple[str, str]]) -> list[str]:
    """`yeniden_planla`nın sokak haritasıyla çalışanı. Listeler kapanan sokakların konumlarıdır:
    `onceki_kapali` plan yapılırken bilinenler, `yeni_kapali` sonradan bildirilenler."""
    basla = time.perf_counter()
    onceki = SokakHaritasi(senaryo, onceki_kapali)
    harita = SokakHaritasi(senaryo, [*onceki_kapali, *yeni_kapali])
    return _rotalari_guncelle(senaryo, plan, onceki, harita, teslim_edilen, basla)


def _rotalari_guncelle(senaryo: Senaryo, plan: dict, onceki: Harita, harita: Harita,
                       teslim_edilen: set[tuple[str, str]], basla: float) -> list[str]:
    araclar = {x.id: x for x in senaryo.araclar}
    oncelik = {n.id: AGIRLIK[n.oncelik] for n in senaryo.ihtiyac_noktalari}
    rotalar, degisen = [], []
    for rota in plan["araclar"]:
        arac = araclar[rota["arac_id"]]
        gecmis = [d for d in rota["duraklar"] if (arac.id, d["nokta_id"]) in teslim_edilen]
        yukler = {d["nokta_id"]: d["yuk"] for d in rota["duraklar"] if (arac.id, d["nokta_id"]) not in teslim_edilen}
        yer = gecmis[-1]["nokta_id"] if gecmis else arac.depo
        yol = [yer, *yukler]
        # Doğrudan ya da dolaşırken kapanan yolu kullanan bacak uzar; eşit uzunlukta başka yol varsa
        # yalnızca geçilecek noktalar değişir.
        if any(harita.km(x, y) > onceki.km(x, y) + EPS or harita.ara_noktalar(x, y) != onceki.ara_noktalar(x, y)
               or harita.yol_cizgisi(x, y) != onceki.yol_cizgisi(x, y)
               for x, y in zip(yol, yol[1:])):
            sira = sirala(harita, yer, arac.hiz_kmsa, {n: oncelik[n] for n in yukler})
            yeni = rota_ciktisi(harita, arac, [(n, yukler[n]) for n in sira], gecmis)
            if yeni != rota:  # aynı yol yeniden bildirildiyse rota zaten günceldir
                degisen.append(arac.id)
                rota = yeni
        rotalar.append(rota)
    if degisen:
        plan.update(araclar=rotalar, **ozet(senaryo, rotalar, time.perf_counter() - basla))
    return degisen
