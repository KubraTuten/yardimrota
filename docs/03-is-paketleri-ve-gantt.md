# 03 · İş paketleri ve Gantt

## İş kırılım yapısı

| Kod | İş paketi | Teslimat ve kabul ölçütü | Sorumlu | Önce bitmesi gereken |
|---|---|---|---|---|
| İP-1 | Gereksinimler ve senaryo | Gereksinim listesi + 3 senaryo JSON dosyası, şemaya uygun | Rua | – |
| İP-2 | Tasarım | Blok şema, ekran taslakları, donmuş API sözleşmesi | Rümeysa + Elif | İP-1 |
| İP-3 | Planlama motoru | S1'i ≤ 30 sn'de çözen, basit ve optimize plan dönen API | Rümeysa | İP-2 |
| İP-4 | Mobil uygulama | İhtiyaç girme → rota görme → teslim onayı akışı (mock ile) | Elif | İP-2 (İP-3 ile paralel) |
| İP-5 | Entegrasyon ve test | Baştan sona akış + 3 senaryonun dolu test tablosu | Rua (+ hepsi) | İP-3, İP-4 |
| İP-6 | Rapor, video ve teslim | Rapor, 2–3 dk video, teslim makbuzu | Rua | İP-5 |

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

## Gantt (H1 = 4 Ocak 2027 haftası)

| Faaliyet | H1<br>4 Oca | H2<br>11 Oca | H3<br>18 Oca | H4<br>25 Oca | H5<br>1 Şub | H6<br>8 Şub | H7<br>15 Şub | H8<br>22 Şub |
|---|---|---|---|---|---|---|---|---|
| İP-1 Gereksinim ve senaryo (Rua) | ██ | ██ | | | | | | |
| İP-2 Tasarım (Rümeysa + Elif) | | ██ | ██ ◆24 Oca | | | | | |
| İP-3 Planlama motoru (Rümeysa) | | | ██ | ██ | ██ | | | |
| İP-4 Mobil uygulama (Elif) | | | ██ | ██ | ██ | | | |
| İP-5 Entegrasyon ve test (Rua + hepsi) | | | | | ██ | ██ | ██ | |
| İP-6 Rapor ve video (Rua) | | | | | | | ██ ◆21 Şub | |
| Tampon (7 gün) | | | | | | | | ██ |

◆ 24 Ocak: API sözleşmesi donar · ◆ 21 Şubat: iç hedef

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title YardımRota 8 haftalık plan
  section Rua
  İP-1 Gereksinim ve senaryo :ip1, 2027-01-04, 14d
  İP-5 Entegrasyon ve test   :ip5, 2027-02-01, 21d
  İP-6 Rapor ve video        :ip6, 2027-02-15, 7d
  section Rümeysa
  İP-2 Tasarım ve API        :ip2a, 2027-01-11, 14d
  İP-3 Planlama motoru       :ip3, 2027-01-18, 21d
  section Elif
  İP-2 Ekran tasarımı ve API :ip2b, 2027-01-11, 14d
  İP-4 Mobil uygulama        :ip4, 2027-01-18, 21d
  section Kilometre taşları
  API sözleşmesi donar       :milestone, 2027-01-24, 0d
  İç hedef                   :milestone, 2027-02-21, 0d
  Tampon                     :2027-02-22, 7d
```

## Resmî tarihler

Hedef yarışma seçildiğinde buraya resmî tarihler yazılacak ve iç tarihler geriye doğru kaydırılacak.

| Resmî son tarih | İç kontrol tarihi | Hazırlığa başlama | Tampon |
|---|---|---|---|
| *(şartnameden)* | | | |
