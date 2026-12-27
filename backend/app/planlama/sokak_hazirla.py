"""OpenStreetMap verisinden sokak ağı dosyasını üretir. Bölge değişirse bir kez çalıştırılır.

1. Ham veriyi indir (kutu: güney, batı, kuzey, doğu):
   curl -A "osm-road-graph/1.0" -o ham.json https://overpass-api.de/api/interpreter --data-urlencode \\
     'data=[out:json];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service)(_link)?$"](38.622,39.112,38.725,39.332);(._;>;);out body qt;'
2. cd backend && python -m app.planlama.sokak_hazirla ham.json

Veri © OpenStreetMap katkıcıları, ODbL 1.0 (openstreetmap.org/copyright).
"""
import gzip
import json
import sys

from .sokak import AG_DOSYASI


def ag_uret(ham: dict) -> dict:
    """Karşılıklı ulaşılabilen en büyük sokak ağı: `dugumler` [enlem, boylam], `kenarlar` [a, b, tek_yon]."""
    konum = {o["id"]: (o["lat"], o["lon"]) for o in ham["elements"] if o["type"] == "node"}
    kenarlar = {}  # (a, b) -> tek yön mü
    for yol in (o for o in ham["elements"] if o["type"] == "way"):
        etiket = yol["tags"]
        if etiket.get("access") in ("private", "no"):
            continue
        varsayilan = "yes" if etiket.get("junction") == "roundabout" or etiket["highway"] == "motorway" else "no"
        yon = etiket.get("oneway", varsayilan)
        dugumler = yol["nodes"][::-1] if yon == "-1" else yol["nodes"]
        for a, b in zip(dugumler, dugumler[1:]):
            if a != b and a in konum and b in konum:
                kenarlar[a, b] = yon in ("yes", "true", "1", "-1")
    ileri, geri = {}, {}
    for (a, b), tek in kenarlar.items():
        for x, y in [(a, b)] if tek else [(a, b), (b, a)]:
            ileri.setdefault(x, []).append(y)
            geri.setdefault(y, []).append(x)
    ana, bakilan = set(), set()
    for d in ileri:
        if d not in bakilan:
            parca = _ulasilan(ileri, d) & _ulasilan(geri, d)
            bakilan |= parca | {d}
            ana = max(ana, parca, key=len)
            if len(ana) > len(ileri) / 2:
                break
    sira = {d: i for i, d in enumerate(sorted(ana))}
    return {"kaynak": "© OpenStreetMap katkıcıları, ODbL 1.0",
            "dugumler": [[round(x, 6) for x in konum[d]] for d in sira],
            "kenarlar": [[sira[a], sira[b], int(tek)] for (a, b), tek in kenarlar.items() if a in ana and b in ana]}


def _ulasilan(komsular: dict, basla: int) -> set[int]:
    gorulen, yigin = {basla}, [basla]
    while yigin:
        for k in komsular.get(yigin.pop(), ()):
            if k not in gorulen:
                gorulen.add(k)
                yigin.append(k)
    return gorulen


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        ag = ag_uret(json.load(f))
    AG_DOSYASI.parent.mkdir(exist_ok=True)
    AG_DOSYASI.write_bytes(gzip.compress(json.dumps(ag, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0))
    print(f"{len(ag['dugumler'])} düğüm, {len(ag['kenarlar'])} kenar, {AG_DOSYASI.stat().st_size // 1024} KB")
