---
name: senaryo-dogrula
description: YardımRota senaryo JSON dosyasını (data/senaryolar/*.json) şemaya ve varsayımlara göre kontrol eder. Yeni senaryo eklenince veya senaryo değişince kullan.
---

# Senaryo doğrulama

Argüman: senaryo dosyasının yolu (ör. `data/senaryolar/s1-temel.json`).

1. Dosyayı `backend/app/models.py` içindeki `Senaryo` modeliyle doğrula:
   `cd backend && python -c "import json,sys; from app.models import Senaryo; Senaryo(**json.load(open(sys.argv[1])))" ../<yol>`
2. Şunları ayrıca kontrol et ve tablo olarak raporla:
   - Depo, nokta, araç sayısı; senaryo adıyla uyumlu mu (S1: 3 depo, 20 nokta, 5 araç)
   - Malzeme başına toplam stok / toplam talep oranı (S2'de yaklaşık %70 olmalı)
   - Talepler `data/README.md` varsayımlarıyla tutarlı mı (kişi × katsayı; %10'dan büyük sapmaları listele)
   - Her öncelik sınıfında en az bir nokta var mı
   - Kapalı yollar bir noktayı tamamen erişilemez bırakıyor mu
3. Dosyayı değiştirme; yalnızca bulguları ve önerilen düzeltmeleri yaz.
