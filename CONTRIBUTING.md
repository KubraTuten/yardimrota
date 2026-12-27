# Çalışma kuralları

## Dallar
- `main` her zaman çalışır durumda. Doğrudan `main`'e push yok, her iş bir PR ile girer.
- Dal adı: `<alan>/<kısa-açıklama>` → `backend/cvrp-rota`, `mobile/saha-ekrani`, `docs/test-sonuclari`, `data/s2-senaryo`

## Commit mesajları
`tür(alan): ne yapıldı` biçiminde, Türkçe:
- `feat(backend): yol kapanmasında yeniden planlama`
- `fix(mobile): senkronizasyonda çift kayıt`
- `docs: risk kaydı güncellendi`
- `data: s2 stok kıtlığı senaryosu`

## PR
- PR açıklamasında ilgili issue (`Closes #12`) ve iş paketi (`İP-3`) yazılır.
- En az bir kişi onaylar. Klasör sahibi son onayı verir: `backend/` Rümeysa, `mobile/` Elif, `docs/` ve `data/` Rua.
- `docs/07-api-sozlesmesi.md` değişikliğini **hem Rümeysa hem Elif** onaylar.

## Issue
- Her iş bir issue. Sorumlu atanır, `İP-x` etiketi ve alan etiketi (`backend`, `mobile`, `veri`, `test`, `rapor`) konur.
- Bir issue en fazla 2–3 günlük iş olmalı; büyükse bölünür.

## Toplantı
Pazartesi 20 dk: geçen hafta ne bitti · bu hafta ne yapılacak · ne engelliyor. Notlar issue yorumu ya da `docs/toplanti-notlari.md` olarak tutulur.
