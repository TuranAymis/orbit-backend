# Lokal geliştirme

Orbit backend'i tamamen bu makinede, hiçbir bulut kaynağına bağlanmadan çalışır. Tek dış bağımlılık PostgreSQL'dir; o da Docker ile lokalde açılır.

## Gereksinimler
- Docker Desktop (veya `docker compose` destekli Docker Engine)
- Python 3.12+

## Tek komutla veritabanı
```bash
docker compose up -d          # postgres:16-alpine, servis adı "db", port 5432
docker compose ps             # STATUS "healthy" olmalı
```
- Kullanıcı / parola: `orbit` / `orbit`; veritabanları: `orbit_db` (uygulama) ve `orbit_test` (testler, ilk açılışta `docker/postgres-init/` ile oluşturulur).
- 5432 doluysa: `ORBIT_DB_PORT=5433 docker compose up -d` ve `.env` içindeki `DATABASE_URL` portunu aynı yap.

## Uygulama
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env          # DATABASE_URL zaten lokal compose'u gösterir
alembic upgrade head          # şemayı lokal veritabanına uygular
python -m app.seed            # isteğe bağlı örnek kullanıcı
uvicorn app.main:app --reload # http://127.0.0.1:8000/docs , /health
```

## Testler
API entegrasyon testleri tabloları TRUNCATE eder; bu yüzden yalnız `orbit_test` kullanılır:
```bash
ORBIT_TEST_DATABASE_URL=postgresql+psycopg://orbit:orbit@localhost:5432/orbit_test python -m pytest
```
`ORBIT_TEST_DATABASE_URL`'i `.env`'e yazma (ayarlar sınıfı bilinmeyen anahtarı kabul etmez); shell'de ver.

Lint (veritabanı ve ek paket istemez):
```bash
python scripts/lint.py
```

## Dış servisler
- E-posta: `EMAIL_SENDER_MODE=console` (varsayılan) doğrulama kodlarını loga yazar, SMTP gerekmez.
- Web Push: `VAPID_*` boşsa push'lar gönderilmez, loglanır.

## Durdurma / sıfırlama
```bash
docker compose down           # durdurur, veri volume'da kalır
docker compose down -v        # veritabanını tamamen siler (orbit-db-data volume)
```

## Canlıya alırken
Production PostgreSQL, hosting ve domain henüz seçilmedi; canlıya alırken karar verilecek. Yayın kapısı: `docs/DEPLOY.md`. Bu compose dosyası yalnız lokal geliştirme içindir, production ayarı değildir.
