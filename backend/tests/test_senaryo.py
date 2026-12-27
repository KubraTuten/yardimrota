import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Senaryo

ORNEK = Path(__file__).resolve().parents[2] / "data" / "senaryolar" / "ornek-mini.json"


def ornek_veri() -> dict:
    return json.loads(ORNEK.read_text(encoding="utf-8"))


def test_ornek_senaryo_gecerli():
    s = Senaryo(**ornek_veri())
    assert len(s.ihtiyac_noktalari) == 3


def test_bilinmeyen_depo_reddedilir():
    veri = ornek_veri()
    veri["araclar"][0]["depo"] = "D9"
    with pytest.raises(ValueError):
        Senaryo(**veri)


def test_senaryo_yukle_ve_getir():
    istemci = TestClient(app)
    assert istemci.get("/saglik").status_code == 200
    assert istemci.post("/senaryolar", json=ornek_veri()).json() == {"senaryo_id": "ornek"}
    assert istemci.get("/senaryolar/ornek").json()["id"] == "ornek"
