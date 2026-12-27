# Sunucu (FastAPI + SQLite)

Sorumlu: **Kübra** (API, veritabanı) · Planlama motoru `app/planlama/`: **Rümeysa** · Uçlar ve alanlar: [API sözleşmesi](../docs/07-api-sozlesmesi.md)

Komutlar `backend/` klasöründe çalıştırılır. Windows için PowerShell, macOS/Linux için terminal.

## 1. Kurulum (bir kez)

Python 3.11 veya üstü gerekir.

**Windows**
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
```

**macOS / Linux**
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
```

Aşağıdaki komutlar Windows içindir. macOS/Linux'ta `.venv\Scripts\python.exe` yerine `.venv/bin/python` yazılır.

## 2. Sunucuyu başlatma

| Nereden bağlanılacak | Komut |
|---|---|
| Yalnızca bu bilgisayar ve emülatör | `.venv\Scripts\python.exe -m uvicorn app.main:app` |
| Aynı Wi-Fi'deki telefon | `.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0` |

Durdurmak için `Ctrl+C`. Tarayıcıda <http://127.0.0.1:8000/docs> bütün uçları gösterir ve denemeye izin verir.

> Sunucuda kullanıcı girişi yoktur. `--host 0.0.0.0` ile aynı ağdaki herkes erişebilir. Yalnızca güvendiğiniz ağda (ev, telefon erişim noktası) kullanın, iş bitince kapatın.

## 3. Senaryoyu yükleme ve plan üretme

Sunucu ilk açıldığında veritabanı boştur. Senaryo yüklenmeden saha ekranı, optimize plan üretilmeden şoför ekranı veri alamaz. İkinci bir pencerede:

**Windows**
```powershell
Invoke-RestMethod http://127.0.0.1:8000/senaryolar -Method Post -ContentType "application/json" -InFile ..\data\senaryolar\ornek-mini.json
Invoke-RestMethod http://127.0.0.1:8000/planlar -Method Post -ContentType "application/json" -Body '{"senaryo_id": "ornek", "yontem": "optimize"}'
Invoke-RestMethod http://127.0.0.1:8000/senaryolar/ornek/aktif-plan
```

**macOS / Linux**
```bash
curl -X POST http://127.0.0.1:8000/senaryolar -H "Content-Type: application/json" --data-binary @../data/senaryolar/ornek-mini.json
curl -X POST http://127.0.0.1:8000/planlar -H "Content-Type: application/json" -d '{"senaryo_id": "ornek", "yontem": "optimize"}'
curl http://127.0.0.1:8000/senaryolar/ornek/aktif-plan
```

Son komut `plan_id`, `surum` ve `arac_idleri` döndürüyorsa sunucu mobil için hazırdır. Plan üretimi birkaç saniye sürer; bu sırada sunucu başka isteklere geç yanıt verir.

Diğer senaryolar aynı klasördedir. Dosya adıyla birlikte `ornek` yerine senaryonun kimliği yazılır:

| Dosya | Kimlik |
|---|---|
| `s1-temel.json` | `s1` |
| `s2-stok-kitligi.json` | `s2` |
| `s3-yol-kapanmasi.json` | `s3` |

### Yeni ihtiyaçtan sonra planı yenileme

Sahadan gelen ihtiyaç kaydedilir, ama mevcut planı kendiliğinden değiştirmez. Planı, sunucuyu çalıştıran kişi (koordinatör) yeniler. İki yoldan biri kullanılır:

- **Komutla:** yukarıdaki `POST /planlar` komutu yeniden çalıştırılır.
- **Tarayıcıdan:** <http://127.0.0.1:8000/docs> → `POST /planlar` → *Try it out* → `{"senaryo_id": "ornek", "yontem": "optimize"}` → *Execute*.

Şoför uygulaması yeni planı birkaç saniye içinde kendiliğinden alır.

> Yeni plan, yapılmış teslimatları hesaba katmaz: bütün araçları depodan ve tam stokla başlatır. Bu yüzden plan, teslimatlar başlamadan yenilenmelidir. Yol kapanınca bir şey yapmak gerekmez, sunucu rotayı kendisi günceller ve teslim edilmiş durakları korur.

## 4. Mobil uygulamayı bağlama

Uygulama ayarları (`mobile/local.properties`) ve telefon hazırlığı mobil README'dedir: [Sunucuya bağlanma](../mobile/README.md#sunucuya-bağlanma), [Telefon hazırlığı](../mobile/README.md#telefon-hazırlığı).

Sunucu tarafında gerçek telefon için:

1. Telefon ve bilgisayar aynı Wi-Fi'ye bağlanır.
2. Sunucu `--host 0.0.0.0` ile başlatılır. Windows güvenlik duvarı sorarsa **özel ağlar** için izin verilir.
3. Telefonun tarayıcısında `http://<bilgisayarın IP'si>:8000/saglik` açılır. `{"durum":"ayakta"}` görünüyorsa bağlantı tamamdır.

## 5. Veritabanı

Kayıtlar `backend/yardimrota.db` dosyasında tutulur, sunucu kapanınca silinmez. Başka bir dosya kullanmak için `YARDIMROTA_DB` ortam değişkeni ayarlanır.

- **Senaryoyu ilk hâline döndürmek:** senaryoyu yeniden yükleyin (3. adım), ardından yeni plan üretin.
- **Her şeyi sıfırlamak:** sunucuyu durdurun, `yardimrota.db` dosyasını silin. Tablolar kendiliğinden yeniden oluşur.

## 6. Sorun giderme

| Belirti | Neden ve çözüm |
|---|---|
| Telefonun tarayıcısı `/saglik`'ı açamıyor | Sunucu `--host 0.0.0.0` ile başlatılmamıştır, IP değişmiştir, cihazlar farklı ağdadır veya güvenlik duvarı engelliyordur |
| Ayarlar doğru ama yine açılmıyor | Okul ve misafir ağları cihazların birbirini görmesini engelleyebilir. Telefonun erişim noktasını açıp bilgisayarı ona bağlayın |
| Tarayıcı açıyor, uygulama bağlanmıyor | `mobile/local.properties` içinde `yardimrota.sahteApi=false` yoktur, `yardimrota.sunucu` adresi yanlıştır veya uygulama ayardan sonra yeniden kurulmamıştır |
| 404 `senaryo_bulunamadi` | Senaryo yüklenmemiştir veya `yardimrota.senaryo` farklıdır (3. adım) |
| 404 `plan_yok` | Optimize plan üretilmemiştir ya da senaryo sonradan yeniden yüklenmiştir (3. adım) |
| `address already in use` / `WinError 10048` | 8000 portu doludur. `--port 8001` ekleyin, mobil adreste de aynı portu yazın |
