# 08 · Geliştirme önerileri

> **Öneri, karar değil.** Ekip geri bildirimlerinden çıkan düzeltme ve eklemeler. Hiçbiri henüz koda geçmedi. Kabul edilenler toplantı notlarına karar olarak yazılır ve ilgili dokümanlar güncellenir.

## 1. Görülen sorunlar

- **İnternet yokken kritik noktalar bilinmiyor.** Sistem önceliği yalnızca saha görevlisinin bildiriminden öğreniyor. Uygulama kaydı telefonda bekletiyor ama merkez bilgiyi bağlantı gelene kadar görmüyor; en çok ihtiyaç olan ilk saatlerde sistem kör kalıyor.
- **Deprem merkezi geç netleşebiliyor.** Büyük bir depremde ilk saatlerde farklı yerler söylenebiliyor. Fay yüzlerce kilometre kırılabildiği için hasar merkez üssünün çevresinde değil, fay boyunca yayılıyor.
- **Afet birden çok şehri etkileyebilir.** Başka illerden gelen araçlar internetsiz kalırsa kritik yerleri ve kapalı yolları zamanında göremiyor. İlk bilgiyle bir köye yönelen araç, sonradan asıl kritik yerin ters yönde ve uzakta olduğunu öğrenebiliyor.
- **Rota planlamada eksikler var** (bölüm 4).

## 2. İnternetsiz rota güncelleme

Harita, sokak ağı ve plan internet varken telefona indirilir. Sonra telsizle gelen kısa mesajlara göre rota telefonda, internetsiz yeniden hesaplanır.

```mermaid
flowchart LR
    M["Merkez (sunucu)<br/>öncelik ve araç ataması"] -- "internet varken" --> I["Şoföre indirilir<br/>harita, sokak ağı, plan"]
    S["Saha görevlisi<br/>kapalı yol, ihtiyaç"] -- "kısa, imzalı mesaj" --> L["Telsiz ağı (LoRa)<br/>araçlar mesajı aktarır"]
    M -- "yayın" --> L
    L --> T["Şoför telefonu<br/>imza ve sürüm denetimi"]
    I -. "önceden" .-> T
    T --> R["Rota telefonda yenilenir"]
```

- **İndirme:** Harita görüntüsü rota hesaplamaya yetmez, sokak ağının da telefonda olması gerekir. Bir şehrin sokak ağı birkaç MB tutar, 5–6 il de telefona sığar. Asıl yeri harita görüntüleri kaplar; yakın zoom yalnızca şehir merkezleri için indirilebilir.
- **Telsiz:** LoRa modülü (örnek: Meshtastic) telefona Bluetooth ile bağlanır. Lisanssız bantta (868 MHz) çalışır, açık arazide birkaç km gider, modüller mesajı birbirine aktarır. Yalnızca kısa mesaj taşır (birkaç yüz bayt); bizim kayıtlarımız birkaç düzine bayttır.
- **Yapay zekânın yeri:** Rotayı klasik algoritma çizer, her seferinde aynı ve açıklanabilir sonuç verir. Yapay zekâ rotaya veri hazırlar: hasarı deprem verisinden tahmin etmek, telsizle gelen serbest metni ya da sesi koda çevirmek.
- **Kimin neye karar verdiği:** Telefon yalnızca kendi rotasını günceller (kapalı yolu dolaşmak, durak sırası). Hangi aracın hangi noktaya ne kadar götüreceğine merkez karar verir; yoksa iki araç aynı köye gidebilir.
- **Güvenlik:** Telsizde herkes yayın yapabilir. Mesajlar dijital olarak imzalanır; telefon yalnızca merkezin ve onaylı görevlilerin imzalı mesajını kabul eder. Her mesajın sürüm numarası, eski bilginin yenisini ezmesini önler.
- **Sınır:** Dağlar menzili keser, aktarma noktası yoksa mesaj ulaşmaz. Telsiz kısa ve kritik mesajlar içindir; haritalar ve tam veriler internet gelince gönderilir.

## 3. Çok şehirli afet

Araç yola çıkarken son hedefine bağlanmaz; son hedef, bilgi netleştikten sonra en geç anda verilir.

- **Ara depo:** Başka illerden gelen araçlar önce afet bölgesinin girişindeki bir ara depoya gider (lojistik alan, havaalanı, stadyum). Son hedef orada, o anki en güncel bilgiyle verilir.
- **İki katmanlı plan:** Bölge katmanı hangi ile ve ara depoya kaç araç, ne kadar malzeme gideceğine karar verir. Şehir katmanı ara depodan çıkan aracın sokak sokak rotasını çizer; şu anki sistem bu katmandır.
- **Yedek stok:** Stoğun bir kısmı başta hiçbir yere bağlanmaz, asıl kritik yer belli olunca ona ayrılır.
- **Tahmini öncelik:** Bildirim gelmeden her noktaya bir başlangıç önceliği verilir. Bunun için afetten önce bilinenler (nüfus yoğunluğu, eski bina oranı, fay hattına uzaklık) ve deprem bilgisi (büyüklük, yer, sarsıntı haritası) kullanılır. Deprem bildiren uygulamalar bu aşamada işe yarar. Sahadan bildirim geldikçe ve merkez bilgisi değiştikçe plan yeniden kurulur.

Repoya gerçek afet ya da kurum verisi konmadığı için bu kısım temsili bir sarsıntı haritası senaryosuyla gösterilir.

## 4. Planlamadaki düzeltmeler

1. **Yeni ihtiyaç bildirimi rotayı değiştirmiyor.** Kritik bir ihtiyaç girilse bile bir sonraki plan üretimini bekliyor. Bildirim de yol kapanması gibi yeniden planlamayı tetiklemeli.
2. **Her araç tek sefer yapıyor** (`backend/app/planlama/__init__.py`). Araç depoya dönüp yeniden yüklenmiyor.
3. **Yeni plan yapılmış teslimatları hesaba katmıyor.** Gün ortasında baştan planlanamıyor.
4. **Öncelik sabit** (kritik = 3, yüksek = 2, normal = 1). Bekleme süresiyle artmıyor, zaman sınırı yok.
5. **Kapalı yol yalnızca bildirilince biliniyor.** Tahmini öncelik ve telsiz önerileri bunu da azaltır.

## 5. Herkese açık ekran

Uygulamayı giriş yapmadan açan herkes, açık yollardan en yakın hastaneye, karakola ve toplanma alanına nasıl gideceğini, ayrıca şehirden çıkmanın en kısa yolunu görür.

- **Gösterilecekler:** Açık ve kapalı yollar; en yakın hastane, karakol, toplanma alanı, yardım dağıtım noktası; oraya açık yollardan giden rota; komşu şehre çıkan en kısa açık rota.
- Şoför rotasıyla aynı sokak ağını ve kapalı yol bilgisini kullanır; indirilmiş ağla internetsiz de çalışır.
- **Yardım koridorları:** Herkes aynı çıkış yoluna yönelirse yardım araçlarının yolu tıkanabilir. Yardım aracı rotalarının geçtiği yollar "yardım koridoru" olarak işaretlenir; herkese açık rota bunlardan olabildiğince kaçınır ya da uyarır.
- **Eski bilgi:** Ekranda "son güncelleme" saati görünür. Hastanenin durumu bilinmiyorsa "durumu bilinmiyor" yazılır.
- **Konum:** Konum telefonda kalır, sunucuya gönderilmez.
- **Veri:** Hastane ve karakollar temsili noktalar olarak eklenir.

Girişsiz kullanıcılar da yol kapanması bildirebilir; bu bildirimler doğrulanmamış olarak gösterilir, bir görevli onaylamadan plana girmez.

## 6. Giriş ve hesaplar

Herkese açık ekran girişsiz açılır; şoförler ve saha görevlileri hesap açıp giriş yapar. Şu an uygulamada giriş yok, rol açılışta seçiliyor ([sunucu bölümü, Sınırlılıklar](rapor/sunucu.md)).

| Rol | Giriş | Hesap açarken | Yapabildikleri |
|---|---|---|---|
| Herkes | Yok | — | Herkese açık ekran, doğrulanmamış yol kapanması bildirimi |
| Şoför | Var | Plaka, araç türü, taşıma kapasitesi (kg ve hacim), bağlı olduğu kuruluş ya da depo | Kendi rotası, teslim onayı |
| Saha görevlisi | Var | Ad, bağlı olduğu kuruluş, görev bölgesi | İhtiyaç ve kapalı yol bildirimi (imzalı, plana girer) |
| Koordinatör | Var | Kuruluş yetkilisi | Hesap onayı, plan üretme |

- **Onay:** Herkes kendini bir kuruluşa bağlı yazabilir. Bu yüzden yeni hesapları bir koordinatör onaylar; onaylanmayan hesabın bildirimi plana girmez.
- **Araç bilgisi plana girer:** Şoförün girdiği kapasite, senaryo dosyasındaki temsili araçların yerini alır. Rota araç türüne göre de çizilebilir (büyük araç dar sokağa girmez).
- **İnternetsiz giriş:** Giriş bir kez internet varken yapılır, telefon oturumu saklar. Telsiz mesajlarını imzalayan anahtar bu hesaba bağlanır.
- **Kişisel veri:** Plaka ve telefon kişisel veri sayılabilir (KVKK). Yalnızca gerekenler saklanır, bağlantı şifreli olur (şu an HTTP). Gösterimde temsili hesaplar kullanılır.

## 7. Kampta yetişecekler

| Öneri | Kampta | Not |
|---|---|---|
| İhtiyaç bildirimi de yeniden planlatsın | Evet | Var olan yeniden planlamanın üzerine kurulur |
| Harita ve sokak ağını telefona indirme | Evet | |
| Telefonda internetsiz rota hesaplama | Evet | Sunucudaki yöntem Kotlin'e aktarılır |
| Kısa, imzalı mesaj biçimi | Evet | API sözleşmesine eklenir |
| Telsiz kanalı benzetimi (gecikmeli, kayıplı) | Evet | Donanım gerektirmez |
| Gerçek LoRa modülüyle deneme | Modül alınırsa | Tanesi birkaç yüz TL, en az 2 gerekir |
| Herkese açık ekran | Evet | Temsili noktalarla |
| Giriş ve hesaplar | Büyük olasılıkla basit hâli | Koordinatör onayı ve şifreli bağlantıyla |
| Çok seferli araçlar, zaman sınırları | Belki | Planlama yönteminde büyük değişiklik |
| Çok şehirli iki katmanlı plan, ara depo | Tasarım ve rapor olarak | Kodlaması büyük olasılıkla yetişmez |
| Yapay zekâyla tahmini öncelik | Tasarım ve rapor olarak | Temsili sarsıntı haritasıyla |

**Ekibin karar vermesi gerekenler:**

- [ ] Hangi öneriler kampa alınsın?
- [ ] LoRa modülü alınsın mı, yoksa yalnızca benzetim mi yapılsın?
- [ ] Herkese açık ekran ve giriş için yeni testler eklensin mi?
- [ ] Bu değişikliklerden sonra video ve afiş yeniden hazırlansın mı?
