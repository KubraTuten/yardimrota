"""Aşama 2: OR-Tools ile çok depolu, kapasite kısıtlı rotalama."""
import math
from dataclasses import dataclass

from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from ..models import Arac, Senaryo
from .dagitim import hedef_miktarlar
from .mesafe import YASAK, Harita
from .ortak import AGIRLIK, EPS, AracPlani, cikar, doldur, ekle, kg_hesapla

# Araca sığmayan işlerden önce düşük öncelikli olanlar bırakılsın.
BIRAKMA_CEZASI = {"kritik": 100, "yuksek": 10, "normal": 1}
TAM_COZUM_SINIRI = 10  # bu durak sayısına kadar tek araç sırası kesin çözülür
COZUCU_SURESI_SN = 5.0


def sirala(harita: Harita, baslangic: str, hiz: float, duraklar: dict[str, int]) -> list[str]:
    """Tek aracın durak sırası: ağırlıklı varış süreleri toplamı en küçük olan.

    `duraklar`: nokta -> öncelik ağırlığı. Kapalı yollar yüzünden hepsine gidilemiyorsa
    ağırlığı en yüksek erişilebilir alt küme döner.
    """
    noktalar = list(duraklar)
    if len(noktalar) > TAM_COZUM_SINIRI:
        isler = [Is(n, {}, 0, duraklar[n], duraklar[n] * 10**7) for n in noktalar]
        arac = Arac(id="tek", depo=baslangic, kapasite_kg=1, hiz_kmsa=hiz)
        sira = [isler[i].nokta for i in _rotala(harita, [arac], isler, {}, COZUCU_SURESI_SN)[0]]
        return sira or yedek_sira(harita, baslangic, hiz, duraklar)
    if not noktalar:
        return []

    def dk(a, b):
        return harita.km(a, b) / hiz * 60 + harita.bosaltma_dk

    n = len(noktalar)
    toplam = sum(duraklar.values())
    kume_agirlik = [sum(duraklar[noktalar[i]] for i in range(n) if k >> i & 1) for k in range(1 << n)]
    # maliyet[(küme, son)] : her bacak, henüz varılmamış durakların ağırlığıyla çarpılır
    maliyet = {(1 << i, i): (dk(baslangic, noktalar[i]) * toplam, None)
               for i in range(n) if dk(baslangic, noktalar[i]) < YASAK}
    for kume in range(1, 1 << n):
        bekleyen = toplam - kume_agirlik[kume]
        for son in range(n):
            if (kume, son) not in maliyet:
                continue
            m = maliyet[(kume, son)][0]
            for j in range(n):
                if kume >> j & 1:
                    continue
                yeni = m + dk(noktalar[son], noktalar[j]) * bekleyen
                anahtar = (kume | 1 << j, j)
                if yeni < maliyet.get(anahtar, (YASAK,))[0]:
                    maliyet[anahtar] = (yeni, son)
    if not maliyet:
        return []
    kume, son = min(maliyet, key=lambda a: (-kume_agirlik[a[0]], maliyet[a][0]))
    if kume != (1 << n) - 1:
        return sirala(harita, baslangic, hiz, {noktalar[i]: duraklar[noktalar[i]] for i in range(n) if kume >> i & 1})
    sira = []
    while son is not None:
        sira.append(noktalar[son])
        onceki = maliyet[(kume, son)][1]
        kume ^= 1 << son
        son = onceki
    return sira[::-1]


def sira_maliyeti(harita: Harita, baslangic: str, hiz: float, duraklar: dict[str, int], sira: list[str]) -> float:
    """Öncelik ağırlıklı varış süreleri toplamı; kapalı yoldan geçen sıra için sonsuz."""
    dakika, yer, toplam = 0.0, baslangic, 0.0
    for nokta in sira:
        dakika += harita.km(yer, nokta) / hiz * 60
        toplam += duraklar[nokta] * dakika
        dakika += harita.bosaltma_dk
        yer = nokta
    return toplam


def yedek_sira(harita: Harita, baslangic: str, hiz: float, duraklar: dict[str, int]) -> list[str]:
    """Çözücü sonuç bulamazsa: en yakın komşu, ardından 2-opt. Erişilemeyen durak listeye girmez."""
    def maliyet(sira):
        return sira_maliyeti(harita, baslangic, hiz, duraklar, sira)

    sira, kalan = [], set(duraklar)
    while kalan:
        yer = sira[-1] if sira else baslangic
        nokta = min(sorted(kalan), key=lambda n: harita.km(yer, n))
        if harita.km(yer, nokta) == YASAK:
            break
        sira.append(nokta)
        kalan.remove(nokta)
    for nokta in sorted(kalan):  # sondan erişilemeyen durağı araya yerleştir
        aday = min((sira[:i] + [nokta] + sira[i:] for i in range(len(sira) + 1)), key=maliyet)
        if maliyet(aday) < YASAK:
            sira = aday

    en_iyi, iyilesti = maliyet(sira), True
    while iyilesti:
        iyilesti = False
        for i in range(len(sira) - 1):
            for j in range(i + 2, len(sira) + 1):
                aday = sira[:i] + sira[i:j][::-1] + sira[j:]
                if (m := maliyet(aday)) < en_iyi - EPS:
                    sira, en_iyi, iyilesti = aday, m, True
    return sira


@dataclass
class Is:
    """Tek araca sığan bir teslimat."""
    nokta: str
    yuk: dict[str, float]
    kg: float
    agirlik: int
    ceza: int  # taşınamazsa ödenecek bedel


def _rotala(harita: Harita, araclar: list[Arac], isler: list[Is],
            stoklar: dict[str, dict[str, float]], sure_sn: float) -> list[list[int]]:
    """Çok depolu CVRP. Araç başına, ziyaret sırasıyla iş numaralarını döner."""
    # Düğümler: başlangıç yerleri, işler, maliyetsiz bitiş (depoya dönüş yok).
    basla = list(dict.fromkeys(a.depo for a in araclar))
    ilk, bitis = len(basla), len(basla) + len(isler)
    yonetici = pywrapcp.RoutingIndexManager(bitis + 1, len(araclar), [basla.index(a.depo) for a in araclar],
                                            [bitis] * len(araclar))
    model = pywrapcp.RoutingModel(yonetici)
    yerler = basla + [i.nokta for i in isler]
    UFUK = 10**6  # saniye
    COK_BUYUK = 10**7  # ufku aştığı için bu bacak seçilemez

    gecisler = []
    for arac in araclar:
        tablo = [[0] * (bitis + 1) for _ in range(bitis + 1)]
        for i in range(bitis):
            for j in range(ilk, bitis):
                if i != j:
                    km = harita.km(yerler[i], yerler[j])
                    servis = harita.bosaltma_dk * 60 if i >= ilk else 0
                    tablo[i][j] = COK_BUYUK if km == YASAK else round(km / arac.hiz_kmsa * 3600 + servis)
        gecisler.append(model.RegisterTransitMatrix(tablo))
    for v, g in enumerate(gecisler):
        model.SetArcCostEvaluatorOfVehicle(g, v)
    model.AddDimensionWithVehicleTransits(gecisler, 0, UFUK, True, "sure")
    sure = model.GetDimensionOrDie("sure")

    def yuk_vektoru(degerler):
        return model.RegisterUnaryTransitVector([0] * ilk + [math.ceil(d - EPS) for d in degerler] + [0])

    model.AddDimensionWithVehicleCapacity(yuk_vektoru(i.kg * 10 for i in isler), 0,
                                          [int(a.kapasite_kg * 10 + EPS) for a in araclar], True, "yuk")
    # Aynı depodan çıkan araçların taşıdığı toplam, depo stokunu aşamaz.
    for malzeme in sorted({m for i in isler for m in i.yuk}) if stoklar else []:
        model.AddDimension(yuk_vektoru(i.yuk.get(malzeme, 0) for i in isler), 0, 10**9, True, f"m_{malzeme}")
        boyut = model.GetDimensionOrDie(f"m_{malzeme}")
        for depo in basla:
            tasinan = [boyut.CumulVar(model.End(v)) for v, a in enumerate(araclar) if a.depo == depo]
            model.solver().Add(model.solver().Sum(tasinan) <= int(stoklar[depo].get(malzeme, 0) + EPS))

    for i, is_ in enumerate(isler):
        indeks = yonetici.NodeToIndex(ilk + i)
        sure.SetCumulVarSoftUpperBound(indeks, 0, is_.agirlik)
        model.AddDisjunction([indeks], is_.ceza)

    ayar = pywrapcp.DefaultRoutingSearchParameters()
    ayar.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    ayar.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    ayar.time_limit.FromMilliseconds(int(sure_sn * 1000))
    cozum = model.SolveWithParameters(ayar)
    if cozum is None:
        return [[] for _ in araclar]
    rotalar = []
    for v in range(len(araclar)):
        rota, indeks = [], cozum.Value(model.NextVar(model.Start(v)))
        while not model.IsEnd(indeks):
            rota.append(yonetici.IndexToNode(indeks) - ilk)
            indeks = cozum.Value(model.NextVar(indeks))
        rotalar.append(rota)
    return rotalar


def optimize_plan(senaryo: Senaryo) -> list[AracPlani]:
    planlar = {a.id: AracPlani(a.id) for a in senaryo.araclar}
    if not senaryo.araclar:
        return []
    harita = Harita(senaryo)
    noktalar = {n.id: n for n in senaryo.ihtiyac_noktalari}
    araclar = {a.id: a for a in senaryo.araclar}
    en_buyuk = max(a.kapasite_kg for a in senaryo.araclar)

    isler = []
    for nokta, miktar in hedef_miktarlar(senaryo).items():
        oncelik = noktalar[nokta].oncelik
        kalan = dict(miktar)
        while parca := doldur(kalan, kalan, en_buyuk, senaryo):  # tek araca sığmayan yük bölünür
            cikar(kalan, parca)
            kg = kg_hesapla(parca, senaryo)
            isler.append(Is(nokta, parca, kg, AGIRLIK[oncelik],
                            int(BIRAKMA_CEZASI[oncelik] * (10**6 + kg * 1000))))
    if isler:
        rotalar = _rotala(harita, senaryo.araclar, isler, {d.id: d.stok for d in senaryo.depolar}, COZUCU_SURESI_SN)
        for arac, rota in zip(senaryo.araclar, rotalar):
            yukler: dict[str, dict] = {}
            for i in rota:
                ekle(yukler.setdefault(isler[i].nokta, {}), isler[i].yuk)
            _sirayla_yaz(planlar[arac.id], yukler, harita, arac, noktalar)
    _bosluklari_doldur(senaryo, harita, planlar, araclar, noktalar)
    return list(planlar.values())


def _sirayla_yaz(plan: AracPlani, yukler: dict, harita: Harita, arac, noktalar: dict) -> None:
    sira = sirala(harita, arac.depo, arac.hiz_kmsa, {n: AGIRLIK[noktalar[n].oncelik] for n in yukler})
    plan.duraklar = [(n, yukler[n]) for n in sira]


def _bosluklari_doldur(senaryo, harita, planlar, araclar, noktalar) -> None:
    """Rotaya sığmayan talepleri araçlarda kalan boş yere, öncelik sırasıyla yerleştirir."""
    stok = {d.id: dict(d.stok) for d in senaryo.depolar}
    kalan = {n.id: dict(n.talep) for n in senaryo.ihtiyac_noktalari}
    bos = {}
    for plan in planlar.values():
        arac = araclar[plan.arac_id]
        bos[arac.id] = arac.kapasite_kg - sum(kg_hesapla(y, senaryo) for _, y in plan.duraklar)
        for nokta, yuk in plan.duraklar:
            cikar(stok[arac.depo], yuk)
            cikar(kalan[nokta], yuk)

    for nokta in sorted(noktalar.values(), key=lambda n: -AGIRLIK[n.oncelik]):
        denenen = set()
        while any(v > EPS for v in kalan[nokta.id].values()):
            adaylar = []
            for plan in planlar.values():
                arac = araclar[plan.arac_id]
                yuk = doldur(kalan[nokta.id], stok[arac.depo], bos[arac.id], senaryo)
                if yuk and arac.id not in denenen:
                    rotada = any(n == nokta.id for n, _ in plan.duraklar)
                    adaylar.append((not rotada, -kg_hesapla(yuk, senaryo), len(plan.duraklar), arac.id, yuk))
            if not adaylar:
                break
            _, _, _, arac_id, yuk = min(adaylar, key=lambda a: a[:4])
            denenen.add(arac_id)
            plan, arac = planlar[arac_id], araclar[arac_id]
            yukler = {n: dict(y) for n, y in plan.duraklar}
            if nokta.id in yukler:
                ekle(yukler[nokta.id], yuk)
                plan.duraklar = [(n, yukler[n]) for n, _ in plan.duraklar]
            else:
                yukler[nokta.id] = yuk
                deneme = AracPlani(arac_id)
                _sirayla_yaz(deneme, yukler, harita, arac, noktalar)
                if len(deneme.duraklar) < len(yukler):  # kapalı yol yüzünden eklenemiyor
                    continue
                plan.duraklar = deneme.duraklar
            cikar(stok[arac.depo], yuk)
            cikar(kalan[nokta.id], yuk)
            bos[arac_id] -= kg_hesapla(yuk, senaryo)
