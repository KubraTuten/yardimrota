# 06 · Test planı

Rua, S1–S3 için **basit plan** ve **optimize plan** sonuçlarını ayrı kaydeder. T2 yalnızca S1 ve S3'ü kapsar. T3 ve T4 mobil uygulamada ölçülür.

| Test | Ölçülen değer | Kabul sınırı | Yöntem | Sorumlu |
|---|---|---|---|---|
| T1 | Karşılanan talep (%) | Optimize planda ≥ %90 (3 senaryonun ortalaması); S2'de kritik noktalar %100 | `POST /planlar` sonucu metrikleri | Rua + Rümeysa |
| T2 | Kritik noktaların ortalama teslim süresi (K6) | S1 ve S3'te basit plana göre ≥ %20 kısa. Bütün noktaların ortalaması ikincil gösterge olarak tabloya yazılır. S2'de süre karşılaştırılmaz (kritik talep T1'de) | Aynı senaryo, 10 tekrar, ortalama. `POST /planlar` metriklerinden (`kritik_ortalama_teslim_dk`) | Rua + Rümeysa |
| T3 | Yeniden planlama süresi | Yol kapanması bildiriminden yeni rotanın şoför ekranında görünmesine ≤ 10 sn | S3, iki telefon, `mobile/araclar/t3_olc.py` (bkz. mobil README "T3 ölçümü") | Rua + Kübra + Elif |
| T4 | Çevrimdışı kayıt bütünlüğü | Uçak modunda girilen 20 kaydın 20'si sunucuya **bir kez** ulaşır | Uçak modu → kayıt → bağlantı → sunucuda sayım | Elif + Kübra + Rua |
| T5 (isteğe bağlı) | Çözüm süresi | S1–S3'te ≤ 30 sn | Zamanlayıcı | Rümeysa |

## Kritik noktalarda teslim süresi

[K6 kararına](toplanti-notlari.md) göre her tekrarda kritik noktaların son teslimat varışlarını (`varis_dk`) alıp ortalamasını hesaplayın. İki yöntemin aynı kritik noktalara ulaştığını kontrol edin. Ulaşılamayan noktaları sıfır dakika saymayın. S2'de kapsam farklı olduğu için süreleri karşılaştırmayın, kritik talep oranını T1'de raporlayın.

Her senaryo ve yöntem için 10 tekrarın ortalamasını alın. Kazanç yüzdesi = 100 × (basit süre − optimize süre) / basit süre. Tüm noktaların ortalamasını da aşağıdaki genel tabloda ikincil gösterge olarak saklayın.

| Senaryo | Basit (dk) | Optimize (dk) | Kazanç (%) |
|---|---|---|---|
| S1 | | | |
| S3 | | | |

## Sonuç tablosu (testlerde doldurulacak)

| Senaryo | Yöntem | Karşılanan talep % | Kritik nokta % | Ort. teslim (dk) | En uzun teslim (dk) | Toplam km | Çözüm süresi (sn) |
|---|---|---|---|---|---|---|---|
| S1 | Basit | | | | | | |
| S1 | Optimize | | | | | | |
| S2 | Basit | | | | | | |
| S2 | Optimize | | | | | | |
| S3 | Basit | | | | | | |
| S3 | Optimize | | | | | | |
