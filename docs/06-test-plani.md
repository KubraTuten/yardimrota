# 06 · Test planı

Testleri Rua yürütür, sonuç tablosunu o doldurur. Her test S1, S2, S3 senaryolarında **basit plan** ve **optimize plan** için ayrı çalıştırılır.

| Test | Ölçülen değer | Kabul sınırı | Yöntem | Sorumlu |
|---|---|---|---|---|
| T1 | Karşılanan talep (%) | Optimize planda ≥ %90 (3 senaryonun ortalaması); S2'de kritik noktalar %100 | `POST /planlar` sonucu metrikleri | Rua + Rümeysa |
| T2 | Kritik noktaların ortalama teslim süresi (K6) | S1 ve S3'te basit plana göre ≥ %20 kısa. Bütün noktaların ortalaması ikincil gösterge olarak tabloya yazılır. S2'de süre karşılaştırılmaz (kritik talep T1'de) | Aynı senaryo, 10 tekrar, ortalama. `POST /planlar` metriklerinden (`kritik_ortalama_teslim_dk` eklenecek) | Rua + Rümeysa |
| T3 | Yeniden planlama süresi | Yol kapanması bildiriminden yeni rotanın şoför ekranında görünmesine ≤ 10 sn | S3, iki telefon, `mobile/araclar/t3_olc.py` (bkz. mobil README "T3 ölçümü") | Rua + Kübra + Elif |
| T4 | Çevrimdışı kayıt bütünlüğü | Uçak modunda girilen 20 kaydın 20'si sunucuya **bir kez** ulaşır | Uçak modu → kayıt → bağlantı → sunucuda sayım | Elif + Kübra + Rua |
| T5 (isteğe bağlı) | Çözüm süresi | S1–S3'te ≤ 30 sn | Zamanlayıcı | Rümeysa |

## T1 ve T2 sonuçları · 27 Aralık 2026

**T1 geçti.** Optimize planın karşıladığı talep üç senaryonun ortalamasında tam %90 oldu. Basit plan da bu orana ulaştı. Fark stok kıtlığında ortaya çıktı. S2'de iki yöntem de toplam talebin %70'ini karşılarken kritik talebin karşılanma oranı %35,7'den %100'e çıktı.

**T2 geçti.** Her iki yöntem de S1 ve S3'te her tekrarda aynı beş kritik noktaya ulaştı. Kritik noktalara teslim hızlanırken tüm noktaların ortalama teslim süresi S1'de 1,9 dk, S3'te 1,6 dk uzadı. S2'de iki yöntemin ulaştığı noktalar farklı olduğundan süreleri karşılaştırmadık.

| Senaryo | Basit (dk) | Optimize (dk) | Kazanç (%) |
|---|---|---|---|
| S1 | 39,5 | 11,7 | 70,4 |
| S3 | 38,2 | 16,8 | 56,0 |

![Talep karşılama ve kritik teslim süreleri](../data/t1-t2.png)

### Tüm noktalar için sonuçlar

| Senaryo | Yöntem | Karşılanan talep % | Kritik nokta % | Ort. teslim (dk) | En uzun teslim (dk) | Toplam km | Çözüm süresi (sn) |
|---|---|---|---|---|---|---|---|
| S1 | Basit | 100 | 100 | 27,4 | 63,1 | 60,9 | <0,01 |
| S1 | Optimize | 100 | 100 | 29,3 | 59,0 | 58,9 | 5,013 |
| S2 | Basit | 70 | 35,7 | 18,3 | 36,8 | 36,0 | <0,01 |
| S2 | Optimize | 70 | 100 | 46,2 | 108,6 | 96,7 | 5,016 |
| S3 | Basit | 100 | 100 | 28,4 | 89,4 | 71,1 | <0,01 |
| S3 | Optimize | 100 | 100 | 30,0 | 62,2 | 63,3 | 5,014 |

Tablodaki her değer 10 tekrarın ortalamasıdır. Kritik nokta yüzdesi, kritik talebin kg cinsinden karşılanan payıdır. Teslim sürelerine yalnızca malzeme alan noktalar girer. Çözüm süresi sunucunun bildirdiği hesaplama süresidir.

### Ölçümü tekrarlama

Backend sürümü `b12a851`. [Ölçüm betiği](../data/t1_t2.py) FastAPI TestClient ve geçici veritabanıyla üç senaryoyu yükler. Her senaryoda iki yöntem için onar kez `POST /planlar` çağırır. [60 ölçümün ham verisi](../data/t1-t2.csv) karşılaştırma için saklanır.

Optimize plan için arama süresi 5 saniyeyle sınırlıdır. [İkinci bilgisayardaki ölçümde](https://github.com/elifsara/yardimrota/pull/48#pullrequestreview-6523255080) S1 ve S3 sonuçları aynı çıktı. S2’de optimize planın ortalama teslim süresi 46,2 yerine 44,5 dakika, toplam mesafesi 96,7 yerine 84,3 km oldu. S2’nin talep karşılama oranları değişmedi. S2 süreleri T2 hesabına girmediği için iki testin sonucu da aynı kaldı.

Backend bağımlılıkları kuruluysa depo kökünde PowerShell ile yeni bir çıktı alın.

```powershell
backend/.venv/Scripts/python.exe data/t1_t2.py | Set-Content -Encoding ascii t1-t2-yeni.csv
```

T3 ve T4 için telefon ölçümleri bekleniyor.
