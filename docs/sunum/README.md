# Sunum

30 Aralık 2026 sunumu için Meryem'in hazırladığı gösterim arayüzü.

| Dosya | Ne için |
|---|---|
| [YardimRota-bilgisayar.html](YardimRota-bilgisayar.html) | Sunumda açılacak dosya. Chrome'da çift tıklayınca açılır, internet gerekmez |
| [YardimRota-telefon.html](YardimRota-telefon.html) | Telefonda göstermek için (Dosyalar → Birlikte aç → Chrome). Bilgisayarda açmayın, aşağıya bakın |
| [YardimRota-yedek-sunum.pdf](YardimRota-yedek-sunum.pdf) | Bilgisayar açılmazsa: aynı 22 ekran sırayla |
| [YardimRota-afis-A3.pdf](YardimRota-afis-A3.pdf) | Stant afişi, A3 dikey. Renkli bastırın |
| [sunum-hazirligi.pdf](sunum-hazirligi.pdf) | Akış ve süreler, 60 saniyelik savunma, sorular ve cevaplar, sabah kontrol listesi |

Bütün sunum sağ ok tuşuyla ilerler: hikâye (10 ekran), kapanış, Proje (7 ekran), Nasıl? (3 ekran). Sol ok geri alır.

## İnceleme (Elif, 29 Aralık)

Bilgisayar sürümü internetsiz Chrome'da sağ okla baştan sona gezildi: 22 ekranın hepsi açıldı, konsolda hata yok, dışarıdan hiçbir şey yüklenmiyor. 3B'yi (WebGL) çalıştıramayan bilgisayarda da çökmüyor; 3B ekranların yerine hazır görüntüler geliyor.

Ekrandaki sayılar ölçüm kayıtlarıyla tutuyor ([test raporu](../rapor/test.md), [ham veri](../../data/t1-t2-sokak.csv)): 44,1 → 16,5 dk ve 41,6 → 16,2 dk (%63 ve %61), %90 karşılanan talep, stok yetmezken %46 → %100, 85,2 → 73,1 km, 6,5 sn, 4,1 sn, 1,0–1,4 sn, 20 alan, 2.000 kişi, 5 kamyon.

**Sunumdan önce:**

1. **Doğru dosya.** İndirilenlerde eski bir `YardimRota-bilgisayar.html` (29 Aralık 11:05) var. Sunumda bu klasördeki dosya açılmalı; eski kopya silinsin.
2. **Telefon ekranları uygulamayla aynı değil.** *Düzeltildi (Meryem, 29 Aralık): ekranların altında "Bu ekranlar anlatım için çizildi" yazıyor, öncelik de artık elle seçilmiyor, #110'daki kuralın kısa hâliyle cevaplardan hesaplanıyor.* İlk inceleme: hikâyedeki üç telefon (1. ve 6. adım) anlatım için çizilmiş. Uygulamada olmayanlar: "120 m sonra sola dön" yön tarifi, "Varınca teslim et" ve "Teslim ettim" düğmeleri, "Yardım arıyorum", kişi sayısına göre dolan miktarlar. Çizimdeki açılış ekranı eski rol seçimi; uygulama artık haritayla açılıyor ([#139](https://github.com/elifsara/yardimrota/pull/139)). Çizimde öncelik elle seçiliyor (Kritik / Yüksek / Normal), uygulamada ise görevlinin cevaplarından hesaplanıyor (#110). Öneri: ekranlara küçük bir "anlatım için çizildi" notu, ve gerçek Android uygulaması telefonda hazır dursun.
3. **Sonuç başlığı.** *Düzeltildi: "yaklaşık 28 dakika".* İlk inceleme: "28 dakika erken ulaştı" yazıyor, ekrandaki sayılar 44 ve 17 (fark 27,6). "Yaklaşık 28 dakika" daha açık olur.
4. **Telefon dosyası bilgisayarda açılırsa.** *Düzeltildi: Merkez bölümü artık hafif sürümle açılıyor.* İlk inceleme: "Merkez" bölümü dosyada olmayan tam sürümü istiyor ve hata veriyor (`YUKLE`, dokunmatik olmayan ekranda `merkez`). Telefonda sorun yok. Bilgisayarda hep bilgisayar dosyası açılmalı.
5. **"Sen ne yaptın?"** cevabı Meryem'in ağzından. Sunan kişi kendi cevabını hazırlasın.

**Sorulabilir:** Ali kapalı yoldan sapıyor ama 7 numaraya yine 20. dakikada varıyor. "Sapınca süre neden değişmedi?" Cevap: kapalı sokağın yanından dolaşınca yol 3,96 km'den 4,05 km'ye çıkıyor, 88 metre uzuyor. Varış 19,8. dakikadan 20,0. dakikaya kayıyor (12 saniye), ekranda ikisi de 20 görünüyor. Bu sayı 7. adımda da yazıyor.
