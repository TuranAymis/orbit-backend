# Orbit: MVP test paketi

Taslak. Şimdilik yalnız "Senden gerekenler" bölümü var; kalan bölümleri MVP kontrolünde `kalite` ajanı yazar.

## 9. Senden gerekenler

| Ne | Neden | Maliyet | Ne zaman |
|---|---|---|---|
| Backend'in yayın hedefi ve sunucu erişimi (#8) | `deploy.yml` içindeki yayın adımı hedef seçilene kadar bilerek hata verir | Seçilen hedefe bağlı | "Canlıya al" dedikten sonra |
| Alan adı ve DNS kaydı | Web ve API için HTTPS adresi gerekir | Alan adına bağlı | "Canlıya al" dedikten sonra |
| Production değerleri: `ENVIRONMENT=production`, `DATABASE_URL`, `JWT_SECRET_KEY`, `BACKEND_CORS_ORIGINS`, SMTP ve `VAPID_*` | Güvenlik denetimi yalnız `ENVIRONMENT=production` iken çalışır; `DATABASE_URL` ve `VAPID_*` değerlerini denetlemez (`docs/security-checklist.md`) | SMTP sağlayıcısına bağlı | "Canlıya al" dedikten sonra |
| GitHub'da `production` ortamına onaylayan kişi ve yalnız `main` sınırı | Yayına ikinci bir onay ekler | Yok | İlk yayından önce |
| `main` için zorunlu kontroller: `Python lint`, `Python tests` | Bugün kırmızı CI ile birleştirme teknik olarak mümkün | Yok | İlk yayından önce |
