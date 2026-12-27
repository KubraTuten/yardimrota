# Senaryo veri biçimi

Sorumlu: **Rua**. Dosyalar `data/senaryolar/` altında durur. Küçük biçim örneği: [`senaryolar/ornek-mini.json`](senaryolar/ornek-mini.json).
Rua'nın hazırlayacağı dosyalar: `s1-temel.json`, `s2-stok-kitligi.json`, `s3-yol-kapanmasi.json`.

Koordinatlar **temsilidir**. Bir ilçe merkezi çevresinde rastgele seçilir ve gerçek bir toplanma alanını göstermez.

## Alanlar

| Alan | Tür | Açıklama |
|---|---|---|
| `id` | metin | `s1`, `s2`… |
| `ad` | metin | Senaryo adı |
| `malzemeler` | nesne | Malzeme kodu → birim ağırlık (kg) |
| `depolar[]` | liste | `id`, `ad`, `konum` [enlem, boylam], `stok` {malzeme: miktar} |
| `ihtiyac_noktalari[]` | liste | `id`, `ad`, `konum`, `kisi`, `oncelik` (`kritik` / `yuksek` / `normal`), `talep` {malzeme: miktar} |
| `araclar[]` | liste | `id`, `depo` (depo id), `kapasite_kg`, `hiz_kmsa` |
| `kapali_yollar[]` | liste | `[nokta_a, nokta_b]` çiftleri (depo id de olabilir) |
| `varsayimlar` | nesne | Talep katsayıları, yol katsayısı, boşaltma süresi |

## Varsayımlar (taslak, Rua günceller)

| Varsayım | Değer |
|---|---|
| Su | Kişi başı günlük 3 L |
| Gıda | 5 kişiye 1 koli (5 kg) |
| Battaniye | Kişi başı 1 adet (2 kg) |
| İlaç kiti | 20 kişiye 1 kit (1 kg) |
| Yol katsayısı | Kuş uçuşu × 1,3 |
| Durak boşaltma süresi | 10 dk |

Bir senaryo dosyasını kontrol etmek için Claude Code'da `/senaryo-dogrula data/senaryolar/<dosya>.json` kullanılabilir.
