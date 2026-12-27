"""Depo kökünde backend sanal ortamıyla çalıştırın. CSV çıktısı stdout'a yazılır."""
import csv
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

DATA = Path(__file__).resolve().parent
sys.path.insert(0, str(DATA.parent / "backend"))


def olc():
    from app.main import app

    tablo = None
    with TestClient(app) as api:
        for dosya in sorted((DATA / "senaryolar").glob("s[123]-*.json")):
            veri = json.loads(dosya.read_text(encoding="utf-8"))
            api.post("/senaryolar", json=veri).raise_for_status()
            kritik = {n["id"] for n in veri["ihtiyac_noktalari"] if n["oncelik"] == "kritik"}
            for tekrar in range(1, 11):
                for yontem in ("basit", "optimize"):
                    istek = {"senaryo_id": veri["id"], "yontem": yontem}
                    plan = api.post("/planlar", json=istek).raise_for_status().json()
                    ulasilan = {d["nokta_id"] for a in plan["araclar"] for d in a["duraklar"]}
                    if veri["id"] != "s2" and kritik - ulasilan:
                        raise ValueError(f"T2 için eksik kritik nokta: {kritik - ulasilan}")
                    satir = {**istek, "tekrar": tekrar, **plan["metrikler"]}
                    if tablo is None:
                        tablo = csv.DictWriter(sys.stdout, fieldnames=satir, lineterminator="\n")
                        tablo.writeheader()
                    tablo.writerow(satir)
                    sys.stdout.flush()


if __name__ == "__main__":
    with TemporaryDirectory() as klasor:
        os.environ["YARDIMROTA_DB"] = str(Path(klasor) / "test.db")
        olc()
