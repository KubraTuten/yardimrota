# 03 · İş paketleri ve Gantt

## İş kırılım yapısı

| Kod | İş paketi | Teslimat ve kabul ölçütü | Sorumlu | Önce bitmesi gereken |
|---|---|---|---|---|
| İP-1 | Gereksinimler ve senaryo | Gereksinim listesi + 3 senaryo JSON dosyası, şemaya uygun | Rua | – |
| İP-2 | Tasarım | Blok şema, ekran taslakları, donmuş API sözleşmesi | Kübra + Elif (API), Meryem (ekranlar) | İP-1 |
| İP-3 | Planlama motoru | S1'i ≤ 30 sn'de çözen, basit ve optimize plan dönen API | Rümeysa (algoritma), Kübra (API) | İP-2 |
| İP-4 | Mobil uygulama | İhtiyaç girme → rota görme → teslim onayı akışı (mock ile) | Elif (veri, senkron), Meryem (ekranlar) | İP-2 (İP-3 ile paralel) |
| İP-5 | Entegrasyon ve test | Baştan sona akış + 3 senaryonun dolu test tablosu | Rua (+ hepsi) | İP-3, İP-4 |
| İP-6 | Rapor, video ve teslim | Rapor, 2–3 dk video, teslim makbuzu | Rua (rapor), Meryem (video), Elif (teslim) | İP-5 |

## Bağımlılık

```mermaid
flowchart LR
  IP1[İP-1 Gereksinim ve senaryo] --> IP2[İP-2 Tasarım]
  IP2 --> IP3[İP-3 Planlama motoru]
  IP2 --> IP4[İP-4 Mobil uygulama]
  IP3 --> IP5[İP-5 Entegrasyon ve test]
  IP4 --> IP5
  IP5 --> IP6[İP-6 Rapor ve video]
```

İP-3 ve İP-4, API sözleşmesi donduktan sonra **aynı anda** yürür. Mobil taraf bu sürede sahte (mock) API kullanır.

## Güncel plan (27–30 Aralık 2026)

Motorun, sunucunun ve ekranların ilk sürümü 27 Aralık'ta çalıştı. Bitiş 21 Şubat 2027'den **30 Aralık 2026**'ya çekildi. Çubuklar, işlerin ortak koda eklendiği günlerdir.

| Faaliyet | Kim | 27 Ara | 28 Ara | 29 Ara | 30 Ara |
|---|---|---|---|---|---|
| İP-1 Gereksinim ve senaryo: dört senaryo | Rua, Nazar | ██ | ██ | | |
| İP-2 Tasarım: ekran taslakları, sunucu sözleşmesi | Kübra, Elif | ██ | ██ ◆ | | |
| İP-3 Planlama motoru: aciliyete göre dağıtım ve rota | Rümeysa, Kübra | ██ | ██ | ██ | |
| İP-4 Mobil uygulama: saha ve şoför ekranları | Elif, Meryem | ██ | ██ | ██ | |
| İP-5 Test: beş test | Rua ve hepsi | ██ | ██ | ██ | |
| İP-6 Rapor ve sunum: rapor, gösterim, afiş | Rua, Elif, Meryem | ██ | ██ | ██ | ██ ◆ |

◆ 28 Aralık: API sözleşmesi donar · ◆ 30 Aralık: son teslim

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title YardımRota güncel plan (son teslim 30 Aralık 2026)
  section Gereksinim
  Dört senaryo (Rua, Nazar)                 :2026-12-27, 2d
  section Tasarım
  Ekran taslakları, sözleşme (Kübra, Elif)  :2026-12-27, 2d
  section Geliştirme
  Planlama motoru (Rümeysa, Kübra)          :2026-12-27, 3d
  Mobil uygulama (Elif, Meryem)             :2026-12-27, 3d
  section Test
  Beş test (Rua ve hepsi)                   :2026-12-27, 3d
  section Teslim
  Rapor, gösterim, afiş (Rua, Elif, Meryem) :2026-12-27, 4d
  Son teslim                                :milestone, 2026-12-30, 0d
```

**Kritik yol:** gereksinim → tasarım → motor ve uygulama → test → rapor. Motor ve uygulama paralel yürüdü; ikisinden biri gecikseydi test de gecikirdi. İlk plandaki 7 günlük tampon kullanılmadı.

## İlk plan: 8 hafta (karşılaştırma için)

Aşağıdaki plan 27 Aralık'ta hazırlanmıştı. İşler beklenenden çok hızlı bitince yukarıdaki plana geçildi; tahminin fazla temkinli olduğu raporda ve sunumda anlatılıyor.

### Gantt (H1 = 4 Ocak 2027 haftası)

| Faaliyet | H1<br>4 Oca | H2<br>11 Oca | H3<br>18 Oca | H4<br>25 Oca | H5<br>1 Şub | H6<br>8 Şub | H7<br>15 Şub | H8<br>22 Şub |
|---|---|---|---|---|---|---|---|---|
| İP-1 Gereksinim ve senaryo (Rua) | ██ | ██ | | | | | | |
| İP-2 Tasarım (Kübra + Elif + Meryem) | | ██ | ██ ◆24 Oca | | | | | |
| İP-3 Planlama motoru (Rümeysa + Kübra) | | | ██ | ██ | ██ | | | |
| İP-4 Mobil uygulama (Elif + Meryem) | | | ██ | ██ | ██ | | | |
| İP-5 Entegrasyon ve test (Rua + hepsi) | | | | | ██ | ██ | ██ | |
| İP-6 Rapor ve video (Rua + Meryem) | | | | | | | ██ ◆21 Şub | |
| Tampon (7 gün) | | | | | | | | ██ |

◆ 24 Ocak: API sözleşmesi donar · ◆ 21 Şubat: iç hedef

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title YardımRota 8 haftalık plan
  section Elif (lider)
  Proje yönetimi             :2027-01-04, 56d
  API sözleşmesi (mobil)     :2027-01-11, 14d
  Mobil veri ve senkron      :2027-01-18, 28d
  section Rua
  İP-1 Gereksinim ve senaryo :2027-01-04, 14d
  İP-5 Test                  :2027-02-01, 21d
  İP-6 Rapor                 :2027-02-15, 7d
  section Rümeysa
  Algoritma ön çalışma       :2027-01-04, 14d
  İP-3 Planlama algoritması  :2027-01-18, 28d
  section Kübra
  Veritabanı ve API sözleşmesi :2027-01-11, 14d
  İP-3 API uçları            :2027-01-25, 21d
  section Meryem
  Ekran taslakları           :2027-01-11, 7d
  İP-4 Ekranlar ve harita    :2027-01-18, 28d
  Video                      :2027-02-15, 7d
  section Kilometre taşları
  API sözleşmesi donar       :milestone, 2027-01-24, 0d
  İç hedef                   :milestone, 2027-02-21, 0d
  Tampon                     :2027-02-22, 7d
```

## Durum (29 Aralık 2026)

| İP | Durum | Kanıt | Kalan |
|---|---|---|---|
| İP-1 | Bitti | Dört senaryo, gereksinimler G1–G7 | – |
| İP-2 | Bitti | API sözleşmesi kodla uyumlu (`docs/07`), ekran taslakları | – |
| İP-3 | Bitti | Aciliyete göre dağıtım ve rota, gerçek sokak ağı, plan en çok 6,5 sn | – |
| İP-4 | Bitti, son düzeltmeler incelemede | Saha, şoför, koordinatör ve herkese açık ekranlar; internetsiz kayıt | Açık mobil PR'ların birleştirilmesi |
| İP-5 | Beş testin dördü geçti | T1, T2, T4, T5 ([test raporu](rapor/test.md)) | T3: yeni rotanın telefona gelmesi, iki telefonla 10 ölçüm (Meryem) |
| İP-6 | Son gün | Rapor, A3 afiş, [sunum](sunum/) | Gösterim videosu (Meryem), son kontrol |

## Resmî tarihler

| Resmî son tarih | İç kontrol tarihi | Hazırlığa başlama | Tampon |
|---|---|---|---|
| **30 Aralık 2026** (kamp teslimi ve sunum) | 29 Aralık akşamı | 27 Aralık | Yok (ilk plandaki 7 gün kullanılmadı) |

Hedef yarışma TEKNOFEST İnsanlık Yararına Teknoloji Yarışması, Afet Yönetimi kategorisi. 2027 şartnamesi çıkınca tarihleri buraya eklenecek.
