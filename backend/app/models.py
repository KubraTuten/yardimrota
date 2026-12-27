"""Senaryo veri modelleri. Biçim: data/README.md"""
from typing import Literal

from pydantic import BaseModel, Field, model_validator

Oncelik = Literal["kritik", "yuksek", "normal"]
Konum = tuple[float, float]  # (enlem, boylam)


class Depo(BaseModel):
    id: str
    ad: str
    konum: Konum
    stok: dict[str, float]


class IhtiyacNoktasi(BaseModel):
    id: str
    ad: str
    konum: Konum
    kisi: int = Field(ge=0)
    oncelik: Oncelik
    talep: dict[str, float]


class Arac(BaseModel):
    id: str
    depo: str
    kapasite_kg: float = Field(gt=0)
    hiz_kmsa: float = Field(gt=0)


class Senaryo(BaseModel):
    id: str
    ad: str
    malzemeler: dict[str, float]  # malzeme kodu -> birim ağırlık (kg)
    depolar: list[Depo]
    ihtiyac_noktalari: list[IhtiyacNoktasi]
    araclar: list[Arac]
    kapali_yollar: list[tuple[str, str]] = []
    varsayimlar: dict[str, float] = {}

    @model_validator(mode="after")
    def kimlikler_tutarli(self) -> "Senaryo":
        depo_idleri = {d.id for d in self.depolar}
        tum_idler = depo_idleri | {n.id for n in self.ihtiyac_noktalari}
        for a in self.araclar:
            if a.depo not in depo_idleri:
                raise ValueError(f"{a.id} aracının deposu yok: {a.depo}")
        for x, y in self.kapali_yollar:
            if x not in tum_idler or y not in tum_idler:
                raise ValueError(f"Kapalı yolda bilinmeyen kimlik: {x}-{y}")
        malzemeler = set(self.malzemeler)
        for kayit in [*self.depolar, *self.ihtiyac_noktalari]:
            miktarlar = kayit.stok if isinstance(kayit, Depo) else kayit.talep
            bilinmeyen = set(miktarlar) - malzemeler
            if bilinmeyen:
                raise ValueError(f"{kayit.id} bilinmeyen malzeme içeriyor: {bilinmeyen}")
        return self


class PlanIstegi(BaseModel):
    senaryo_id: str
    yontem: Literal["basit", "optimize"] = "optimize"
