# Mobil uygulama (Android)

Sorumlu: **Elif**. Görevler: [docs/02-roller-ve-gorevler.md](../docs/02-roller-ve-gorevler.md#elif-sara-han-mobil-uygulama)

## Projeyi oluşturma (H1)

1. Android Studio → *New Project* → **Empty Activity (Compose)**
2. Ad: `YardimRota`, paket: `com.yardimrota.app`, konum: bu `mobile/` klasörü, Min SDK 26, dil Kotlin, Gradle Kotlin DSL
3. İlk derlemeden sonra commit at: `feat(mobile): proje iskeleti`

## Bağımlılıklar

| Amaç | Kütüphane |
|---|---|
| Arayüz | Jetpack Compose, Material 3, Navigation Compose |
| Durum | ViewModel, StateFlow |
| Ağ | Retrofit + OkHttp + kotlinx.serialization |
| Yerel kayıt | Room |
| Arka plan senkronizasyon | WorkManager |
| Harita | osmdroid (OpenStreetMap, API anahtarı gerekmez) |

## Paket yapısı (öneri)

```
com.yardimrota.app
├── data/
│   ├── remote/     # Retrofit arayüzü (docs/07), DTO'lar
│   ├── local/      # Room: BekleyenKayit, Ihtiyac, Teslimat
│   └── repo/       # Önce yerele yaz, sonra kuyruğa ekle
├── sync/           # SenkronWorker (WorkManager)
├── ui/
│   ├── rol/        # Rol seçimi
│   ├── saha/       # İhtiyaç girişi, yol kapanması
│   └── sofor/      # Harita, rota, teslim onayı
└── MainActivity.kt
```

## Ekranlar

1. **Rol seçimi:** Saha görevlisi / Şoför
2. **Saha → İhtiyaç girişi:** nokta seç, kişi sayısı, 4 malzeme, öncelik → *Kaydet* (internet yoksa da kaydedilir)
3. **Saha → Yol kapanması:** iki nokta seç → *Bildir*
4. **Şoför → Rota:** araç seç, haritada çizgi + numaralı duraklar, alt listede duraklar
5. **Şoför → Durak detayı:** yük listesi, teslim edilen miktarı düzenle → *Teslim edildi*
6. Üst çubukta senkronizasyon durumu: "3 kayıt bekliyor" / "Güncel"

## Çevrimdışı kural

Her kayıt önce Room'a `cihaz_kayit_id = UUID.randomUUID()` ile yazılır, sonra WorkManager ile gönderilir. Sunucu aynı kimliği iki kez işlemez (bkz. [API sözleşmesi](../docs/07-api-sozlesmesi.md)). Test: T4 ([test planı](../docs/06-test-plani.md)).

## Sunucuya bağlanma

Emülatörden yerel sunucu: `http://10.0.2.2:8000/`. Gerçek telefon: bilgisayarla aynı Wi-Fi'de bilgisayarın IP'si, sunucu `uvicorn app.main:app --host 0.0.0.0`.
