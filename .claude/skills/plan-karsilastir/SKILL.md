---
name: plan-karsilastir
description: YardımRota'da bir senaryo için basit ve optimize planı üretip metrikleri karşılaştırır, docs/06-test-plani.md sonuç tablosunu doldurmaya hazır satırlar verir. Test haftalarında (İP-5) kullan.
---

# Plan karşılaştırma

Argüman: senaryo kimliği veya dosyası (ör. `s2` ya da `data/senaryolar/s2-stok-kitligi.json`).

1. Sunucunun çalıştığını kontrol et (`GET /saglik`). Çalışmıyorsa kullanıcıya `cd backend && uvicorn app.main:app` komutunu öner; kendin uzun süreli süreç başlatma.
2. Senaryoyu `POST /senaryolar` ile yükle.
3. `POST /planlar` ile `yontem: "basit"` ve `yontem: "optimize"` planlarını üret. T2 için her yöntemi 10 kez çalıştırıp ortalama al.
4. `docs/06-test-plani.md` sonuç tablosuyla aynı sütunlarda iki satır üret ve kabul sınırlarına göre GEÇTİ/KALDI yaz:
   - T1: optimize karşılanan talep ≥ %90; S2'de kritik nokta %100
   - T2: optimize ortalama teslim süresi basit plana göre ≥ %20 kısa
5. Sonuçları uydurma. Uç 501 dönüyorsa veya hata varsa bunu olduğu gibi raporla.
