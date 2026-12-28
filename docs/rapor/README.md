# YardımRota · Afet sonrası yardım dağıtım planlaması

**Proje raporu taslağı · 28 Aralık 2026**

Rapor editörü Rua Melhem · İç teslim hedefi 21 Şubat 2027

Beş sayfalık özet taslağı [Word](YardimRota-taslak.docx) veya [PDF](YardimRota-taslak.pdf) olarak açabilirsiniz. T3 ve T4 telefon ölçümleri ile arayüz incelemesi tamamlandığında iki dosya da güncellenecek.

## Özet

YardımRota, saha ekiplerinin bildirdiği ihtiyaçları depo stokları ve araç kapasiteleriyle eşleştirir. Koordinatör dağıtım planını oluşturur, şoför durakları takip eder ve teslimatı onaylar. Bir yol kapandığında sistem etkilenen rotayı yeniden hesaplar.

Sokak ağıyla yapılan [T1 ve T2 ölçümlerinde](test.md) optimize plan, üç senaryonun ortalamasında talebin %90'ını karşıladı. Stok kıtlığında iki yöntem de toplam talebin %70'ini karşılarken kritik talebin karşılanma oranı basit planda %46,4, optimize planda %100 oldu.

Kritik noktalara ortalama teslim süresi temel senaryoda (S1) %62,6, yol kapanmasında (S3) %61,1 kısaldı. Tüm noktalar birlikte değerlendirildiğinde ortalama süre S1'de 1,7 dakika, S3'te 2,3 dakika uzadı.

## Senaryolar

Üç senaryoda da 3 depo, 5 araç ve 20 noktada 2.000 kişi var. S1'de stok her malzeme için talebin %115'i, S2'de %70'idir. S3'te S1'in stokları korunur ve dört sokak parçası kapanır. [K9 kararıyla](../toplanti-notlari.md) sokak ağına geçerken araçların yola erişimini iyileştirmek için üç depo ile N13 ve N18 noktalarının temsili konumları değiştirildi. Üç [senaryo dosyasında](../../data/README.md) da aynı güncel konumlar kullanıldı.

## Bölümler ve sorumlular

| Bölüm | Sorumlu | İçerik |
|---|---|---|
| 1. [Problem ve hedefler](../01-proje-karti.md) | Rua ve Elif | Kullanıcılar, kapsam ve başarı ölçütleri |
| 2. [Senaryolar](../../data/README.md) | Rua | İhtiyaçlar, stoklar ve yol kapanmaları |
| 3. [Algoritma](algoritma.md) | Rümeysa | Dağıtım, rota seçimi ve karşılaştırma yöntemi |
| 4. [Sunucu](sunucu.md) | Kübra | API, kayıt bütünlüğü ve yeniden planlama |
| 5. [Mobil veri katmanı](mobil.md) | Elif | Yerel kayıt, senkronizasyon ve önbellek |
| 6. Arayüz ve harita | Meryem | [Ekran görüntüleri](../ekran-goruntuleri/) taslağa eklendi. Arayüz açıklamalarının incelemesi bekleniyor. |
| 7. [Testler ve bulgular](test.md) | Rua | T1 ve T2 sonuçları, T3 ve T4 ölçüm planı |
| 8. Sonuç ve sınırlılıklar | Rua | Telefon ölçümlerinden sonra güncellenecek |
| Video | Meryem | [Senaryo](video-senaryosu.md) hazır, çekim bekleniyor |

## Sonuç ve sınırlılıklar

Ölçümlerde önceliklendirme, sınırlı stoğun kritik noktalara ulaşan payını artırdı. Bu kazanımın diğer teslimatlara etkisini değerlendirmek için kritik noktaların ve tüm noktaların sürelerini birlikte raporluyoruz.

Mesafeler [OpenStreetMap](https://www.openstreetmap.org/copyright) sokak ağı üzerinden hesaplanır. Konumlar temsilidir. Model canlı trafik ve değişen yol koşullarını hesaba katmaz. Her kapanma bildirimi yalnızca iki kavşak arasındaki bir sokak parçasını kapsar. Birden fazla sokağı etkileyen bir olay için ayrı bildirimler gerekir. T3 ve T4 telefon ölçümleri tamamlandığında bu bölüme mobil gecikme ve çevrimdışı kayıt sonuçları eklenecek.

## Teslim öncesi kontrol

- [ ] Takım adı, kategori ve teslim biçimini doğrula.
- [ ] Arayüz bölümünü ve açıklamalı ekran görüntülerini ekle.
- [ ] Algoritma bölümündeki ön denemeleri S1–S3 sonuçlarından ayrı göster.
- [ ] T3 ve T4 kanıtlarını ekleyip sunucu, mobil ve test bölümlerini karşılaştır.
- [ ] Bölümleri tek belgede birleştir, tablo ve şekil numaralarını kontrol et.
- [ ] Gösterim videosunu (2–3 dk), son raporu ve teslim makbuzunu doğrula.

İlgili kayıtlar [proje kararları](../toplanti-notlari.md), [test planı](../06-test-plani.md) ve [İP-6 teslim görevi](https://github.com/elifsara/yardimrota/issues/4).
