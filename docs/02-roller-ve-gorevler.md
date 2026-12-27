# 02 · Roller ve görevler

Ekipte üç rol var. Herkesin bir **ana alanı** ve bir **yedek alanı** var. Biri yoğun olduğunda (sınav, hastalık) işi yedeği devralır.

| Kişi | Ana rol | Yedek olduğu alan | Sahip olduğu klasörler |
|---|---|---|---|
| **Rua Melhem** (@RUAMELHEM) | Takım lideri: gereksinim, veri, test, rapor | Sunucu (API uçlarının testi) | `docs/`, `data/` |
| **Rümeysa Akbulut** (@RumeysaAkbulut) | Algoritma ve sunucu | Veri (senaryo üretimi) | `backend/` |
| **Elif Sara Han** (@elifsara) | Mobil uygulama | Test (uygulama içi senaryolar, video çekimi) | `mobile/` |

"Sahip" demek, o klasördeki PR'ı **son onaylayan** kişi demek. Herkes her yere katkı verebilir.

---

## Rua Melhem: takım lideri, veri, test ve rapor

### Sorumluluklar
1. **Gereksinimler (İP-1):** Kullanıcı rollerini ve işlevsel/işlevsel olmayan gereksinimleri `docs/01-proje-karti.md` ve bir gereksinim listesine yazar. Kabul ölçütlerini netleştirir.
2. **Senaryo verisi (İP-1):** `data/senaryolar/` altına 3 senaryo hazırlar ([biçim](../data/README.md)):
   - **S1 Temel:** 3 depo, 20 nokta, 5 araç, stok talebe yetiyor.
   - **S2 Stok kıtlığı:** Toplam stok talebin yaklaşık %70'i. Öncelik kuralı burada sınanır.
   - **S3 Yol kapanması:** S1 + 4 kapalı yol + plan sırasında 1 yeni kapanma.
   Talepler nüfusa oranla üretilir: kişi başı günlük 3 L su, 5 kişiye 1 gıda kolisi, kişi başı 1 battaniye (varsayım). Bütün varsayımlar `data/README.md`'ye yazılır.
3. **Basit plan (baseline):** "En yakın nokta önce, ilk gelen ilk alır" kuralını tanımlar. Rümeysa'yla birlikte kodlanır ve karşılaştırmanın sabit referansı olur.
4. **Test (İP-5):** `docs/06-test-plani.md`'deki testleri yürütür, sonuç tablosunu doldurur, hataları issue olarak açar.
5. **Proje yönetimi:** Haftalık 20 dakikalık toplantı (pazartesi), GitHub Projects panosu, risk kaydının haftalık güncellenmesi, takvim takibi.
6. **Rapor ve video (İP-6):** Teknik rapor, 2–3 dakikalık gösterim videosu, teslim ve son dosya kontrolü.

### Gerekli beceriler
- Markdown, GitHub Issues/Projects
- Temel Python (JSON üretme, pandas ile sonuç tablosu, matplotlib ile grafik)
- Proje planlama: SMART hedef, iş kırılım yapısı, Gantt, risk matrisi
- Rapor yazımı, video kurgusu (ör. DaVinci Resolve, CapCut)

### Haftalık görevler
| Hafta | Görev | Çıktı |
|---|---|---|
| H1 (4–10 Oca) | Gereksinim listesi, senaryo varsayımları | `docs/01`, `data/README.md` güncel |
| H2 (11–17 Oca) | S1, S2, S3 JSON dosyaları; baseline kuralının tanımı | `data/senaryolar/s1–s3.json` |
| H3 (18–24 Oca) | API sözleşmesinin gözden geçirilmesi (dondurma toplantısı) | `docs/07` onaylı |
| H4 (25–31 Oca) | Test betiği taslağı, sonuç tablosu şablonu | `docs/06` tablo şablonu |
| H5 (1–7 Şub) | Motor çıktılarıyla ilk testler (T1, T2) | İlk sonuç tablosu |
| H6 (8–14 Şub) | Baştan sona testler (T3, T4), hata issue'ları | Test kayıtları |
| H7 (15–21 Şub) | Rapor, video çekimi ve kurgusu | Rapor + video (iç hedef 21 Şubat) |
| H8 (22–28 Şub) | Tampon: düzeltmeler, son kontrol, teslim | Teslim makbuzu |

---

## Rümeysa Akbulut: algoritma ve sunucu

### Sorumluluklar
1. **Veri modeli (İP-2):** Senaryo JSON'una karşılık gelen Pydantic modelleri (`backend/app/models.py`) ve SQLite tabloları (ihtiyaç, yol kapanması, plan, teslimat).
2. **API sözleşmesi (İP-2):** `docs/07-api-sozlesmesi.md`'yi Elif'le birlikte yazar. **24 Ocak'ta donar**; bundan sonraki değişiklikler PR ile ve Elif'in onayıyla yapılır.
3. **Planlama motoru (İP-3)** iki aşamalı çalışır:
   - **Aşama 1, dağıtım:** Hangi depodan hangi noktaya ne kadar malzeme gideceği. Öncelik ağırlıklı açgözlü yöntemle başlanır: kritik > yüksek > normal; stok yetmezse önce kritik noktalar asgari ihtiyaca kadar doldurulur. İsteğe bağlı olarak OR-Tools doğrusal programlamayla iyileştirilir.
   - **Aşama 2, rota:** Kapasite kısıtlı araç rotalama (CVRP) OR-Tools ile, kapalı yollar mesafe matrisinde "geçilemez" olarak işaretlenir. Çözüm süresine sınır konur (≤ 30 sn). Yedek olarak en yakın komşu + 2-opt yöntemi.
   - Hem **basit plan** hem **optimize plan** aynı çıktı biçiminde döner, böylece karşılaştırılabilir.
4. **Metrikler:** Karşılanan talep (%, kritik noktalar ayrıca), ortalama ve en uzun teslim süresi, toplam mesafe. Bunlar plan yanıtına eklenir.
5. **API (İP-3):** FastAPI uç noktaları, **cihaz_kayit_id** ile tekrar gelen kayıtların tek kez işlenmesi (çevrimdışı senkronizasyon için şart).
6. **Yeniden planlama:** Yol kapanması bildirilince ilgili araçların kalan rotası yeniden hesaplanır (≤ 10 sn hedef).
7. **Birim testleri:** `backend/tests/` (pytest), ana dala her PR'da çalışır.

### Gerekli beceriler
- Python 3.11+, FastAPI, Pydantic, SQLite (SQLModel veya sqlite3)
- Google OR-Tools (routing ve linear solver), temel optimizasyon (VRP, açgözlü yöntemler)
- Haversine mesafe hesabı, mesafe/süre matrisi
- pytest, REST API tasarımı, JSON

### Haftalık görevler
| Hafta | Görev | Çıktı |
|---|---|---|
| H1 | OR-Tools ve FastAPI ön çalışması; Rua'yla senaryo biçimini kesinleştirme | `data/README.md` şeması onaylı |
| H2 | Pydantic modelleri, senaryo yükleme ve doğrulama | `POST /senaryolar` çalışıyor |
| H3 | API sözleşmesi (Elif'le), sahte (mock) yanıtlar | `docs/07` donmuş + mock uçlar |
| H4 | Aşama 1 dağıtım + basit plan | S1'de iki plan da üretiliyor |
| H5 | Aşama 2 rota (CVRP), metrikler | `POST /planlar` gerçek sonuç dönüyor |
| H6 | İhtiyaç/teslimat/yol kapanması uçları, yeniden planlama, tekil kayıt | Mobil entegrasyonu tamam |
| H7 | Performans iyileştirme, hata düzeltme, rapora teknik bölüm | Rapor "Algoritma" bölümü |
| H8 | Tampon | – |

---

## Elif Sara Han: mobil uygulama

### Sorumluluklar
1. **Ekran tasarımı (İP-2):** Figma veya kâğıt üzerinde taslaklar:
   - Rol seçimi (saha görevlisi / şoför)
   - **Saha:** nokta seçimi → kişi sayısı + malzeme talepleri + öncelik → kaydet; kapalı yol bildir
   - **Şoför:** araç seçimi → haritada rota ve duraklar → durak detayında "teslim edildi" (miktar düzenlenebilir)
   - Senkronizasyon durumu göstergesi (bekleyen kayıt sayısı)
2. **API sözleşmesi (İP-2):** Rümeysa'yla birlikte. Mobilin ihtiyaç duyduğu alanları sözleşmeye yazdırır.
3. **Uygulama (İP-4):**
   - Kotlin + Jetpack Compose, MVVM, Navigation Compose
   - Retrofit + kotlinx.serialization (veya Moshi) ile API
   - **Room** ile yerel kayıt; her kayda `cihaz_kayit_id` (UUID) verilir
   - **WorkManager** ile bağlantı gelince bekleyen kayıtları gönderme (tekrar deneme, üstel bekleme)
   - **osmdroid** ile OpenStreetMap haritası, rota çizgisi ve durak işaretleri (ücretsiz, API anahtarı gerekmez)
   - H3–H4'te sunucu hazır değilken sahte (mock) API ile geliştirme
4. **Uygulama içi testler:** Uçak modunda kayıt girip sonra senkronizasyonu doğrulama (T4), video için ekran kaydı.

### Gerekli beceriler
- Kotlin, Jetpack Compose, Android Studio
- MVVM, StateFlow, Navigation Compose
- Retrofit/OkHttp, JSON serileştirme
- Room, WorkManager
- osmdroid (harita), temel UI/UX

### Haftalık görevler
| Hafta | Görev | Çıktı |
|---|---|---|
| H1 | Proje iskeleti (Android Studio), bağımlılıklar, rol seçim ekranı | `mobile/` derleniyor |
| H2 | Ekran taslakları, gezinme akışı | Taslaklar `docs/` altında |
| H3 | API sözleşmesi (Rümeysa'yla), mock API, Room şeması | `docs/07` donmuş |
| H4 | Saha ekranları: ihtiyaç girişi ve yol kapanması, yerel kayıt | Saha akışı mock ile çalışıyor |
| H5 | Şoför ekranları: harita, rota, teslim onayı | Şoför akışı mock ile çalışıyor |
| H6 | Gerçek API'ye geçiş, WorkManager senkronizasyonu | Baştan sona akış çalışıyor |
| H7 | Hata düzeltme, arayüz cilası, video için ekran kayıtları | Gösterim kayıtları |
| H8 | Tampon | – |

---

## Ortak kurallar

- **Haftalık toplantı:** Pazartesi, 20 dk. Herkes 3 soruyu cevaplar: geçen hafta ne bitti, bu hafta ne yapılacak, ne engelliyor?
- **Görev takibi:** Her iş bir GitHub issue'su. Issue'ya sorumlu atanır, iş paketi etiketi (`İP-3` vb.) konur.
- **Kritik tarihler:** 24 Ocak API sözleşmesi donar · 7 Şubat motor ve uygulama mock'la hazır · 14 Şubat baştan sona akış · 21 Şubat iç hedef.
- **Görev devri:** Biri bir hafta boyunca çalışamayacaksa pazartesi toplantısında söyler, yedeği işi alır.
