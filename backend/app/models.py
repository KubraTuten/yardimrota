"""Senaryo veri modelleri. Biçim: data/README.md"""
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

Oncelik = Literal["kritik", "yuksek", "normal"]
Konum = tuple[float, float]  # (enlem, boylam)
Miktar = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class Depo(BaseModel):
    id: str
    ad: str
    konum: Konum
    stok: dict[str, Miktar]


class IhtiyacNoktasi(BaseModel):
    id: str
    ad: str
    konum: Konum
    kisi: int = Field(ge=0)
    oncelik: Oncelik
    talep: dict[str, Miktar]


class Arac(BaseModel):
    id: str
    depo: str
    kapasite_kg: float = Field(gt=0)
    hiz_kmsa: float = Field(gt=0)


class Senaryo(BaseModel):
    id: str
    ad: str
    malzemeler: dict[str, Annotated[float, Field(gt=0)]]  # malzeme kodu -> birim ağırlık (kg)
    depolar: list[Depo]
    ihtiyac_noktalari: list[IhtiyacNoktasi]
    araclar: list[Arac]
    kapali_yollar: list[tuple[str, str]] = []
    varsayimlar: dict[str, float] = {}

    @model_validator(mode="after")
    def kimlikler_tutarli(self) -> "Senaryo":
        depo_idleri = {d.id for d in self.depolar}
        tum_idler = depo_idleri | {n.id for n in self.ihtiyac_noktalari}
        if len(tum_idler) != len(self.depolar) + len(self.ihtiyac_noktalari):
            raise ValueError("Depo ve nokta kimlikleri benzersiz olmalı")
        if len({a.id for a in self.araclar}) != len(self.araclar):
            raise ValueError("Araç kimlikleri benzersiz olmalı")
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


class SahaKaydi(BaseModel):
    """Mobilden gelen her kayıt; aynı cihaz_kayit_id ikinci kez işlenmez."""
    cihaz_kayit_id: UUID
    zaman: datetime


class IhtiyacKaydi(SahaKaydi):
    senaryo_id: str
    nokta_id: str
    kisi: int = Field(ge=0)
    oncelik: Oncelik
    talep: dict[str, Miktar]


class YolKapanmasi(SahaKaydi):
    senaryo_id: str
    a: str
    b: str


class TeslimatKaydi(SahaKaydi):
    plan_id: str
    arac_id: str
    nokta_id: str
    teslim_edilen: dict[str, Miktar]
