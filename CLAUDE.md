# CLAUDE.md

YardımRota: afet sonrası yardım dağıtım planlama sistemi (eğitim projesi, temsili veri).

- Dil: Doküman, commit mesajı, kod içi yorum ve değişken adları **Türkçe** (Türkçe karaktersiz tanımlayıcılar: `ihtiyac_noktalari`).
- Klasör sahipleri: `backend/` Rümeysa, `mobile/` Elif, `docs/` ve `data/` Rua. Başkasının alanında büyük değişiklik önerirken PR açıklamasında belirt.
- API sözleşmesi tek doğru kaynak: `docs/07-api-sozlesmesi.md`. Kod ile sözleşme çelişirse önce sözleşmeyi güncelleyen PR.
- Senaryo biçimi: `data/README.md`, model: `backend/app/models.py`. İkisi birlikte değişir.
- Gerçek afet verisi, gerçek kişi veya kurum bilgisi eklenmez.
- Sunucu testleri: `cd backend && pytest`.
- Proje becerileri: `.claude/skills/` (`senaryo-dogrula`, `plan-karsilastir`, `api-sozlesmesi`).
