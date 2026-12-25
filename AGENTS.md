# Orbit Backend

Yerel sosyal topluluk ve etkinlik platformu Orbit'in FastAPI arka ucu: kimlik doğrulama, kullanıcılar, gruplar, üyelikler, etkinlikler, sohbet (gerçek zamanlı), konum tabanlı keşif, bildirimler (Web Push), rozetler ve ödemeler. Web ve mobil istemciler aynı backend sözleşmelerini kullanır.

## Stack
- Python 3.12+ (CI 3.12), FastAPI, Pydantic v2 + pydantic-settings
- PostgreSQL (CI'da `postgres:16`), SQLAlchemy 2.0 ORM, Alembic migration'ları
- JWT bearer kimlik doğrulama (python-jose), bcrypt parola hash'i
- Web Push: `pywebpush` + VAPID
- Test: pytest + httpx (`TestClient`)
- Bağımlılıklar: `requirements.txt`, `requirements-dev.txt` (proje içi venv)

## Komutlar
- Kurulum: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt -r requirements-dev.txt`
- Ortam: `cp .env.example .env` (gerçek değerler asla commit edilmez)
- Lokal Postgres: `docker compose up -d` (postgres:16-alpine, `orbit_db` + `orbit_test`), durdur `docker compose down`, sıfırla `docker compose down -v`; ayrıntı `docs/LOCAL_DEV.md`
- Migration: `alembic upgrade head`; model değişikliğinde `alembic revision --autogenerate -m "..."`
- Seed: `python -m app.seed`
- Çalıştır: `uvicorn app.main:app --reload` (Swagger `/docs`, sağlık `/health`)
- Test: `python -m pytest`. API entegrasyon testleri için ayrı bir Postgres ve `ORBIT_TEST_DATABASE_URL` gerekir (yoksa atlanır):
  Lokal compose ile: `ORBIT_TEST_DATABASE_URL=postgresql+psycopg://orbit:orbit@localhost:5432/orbit_test python -m pytest`; ya da ayrı container:
  `docker run -d --name orbit-test-pg -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=pw -e POSTGRES_DB=orbit_test -p 55433:5432 postgres:16`
  `ORBIT_TEST_DATABASE_URL=postgresql+psycopg://postgres:pw@localhost:55433/orbit_test python -m pytest`
- Lint: `python scripts/lint.py` (yalnız standart kütüphane; sözdizimi, tanımsız ad, kullanılmayan import, çıplak `except`, unutulmuş `breakpoint()`)
- VAPID anahtarı üretme: `python scripts/generate_vapid_keys.py`
- Yedek/geri yükleme: `scripts/db_backup.sh`, `scripts/db_restore.sh`, `scripts/db_restore_check.sh` (bkz. `docs/backup-restore.md`)
- CI (`.github/workflows/ci.yml`): PR'da ve `main`'e push'ta lint ve Postgres 16 servisiyle `pytest`.
- Yayın kapısı (`.github/workflows/deploy.yml`): yalnız elle çalışır, varsayılanı yalnız kontroldür; yayın hedefi henüz tanımlı değil. Ajan bu workflow'u çalıştırmaz (`docs/DEPLOY.md`).

## Yapı
- `app/main.py` — uygulama girişi; `app/api/routes/` — HTTP ve WebSocket uçları (`chat_ws.py`)
- `app/models/`, `app/schemas/`, `app/crud/`, `app/services/` — model, şema, veri erişimi ve iş mantığı ayrımı
- `app/core/` — ayarlar, veritabanı, güvenlik, istisnalar, operasyon logu
- `app/tests/` — pytest (`conftest.py` Alembic migration'larını uygular ve API testleri arasında tabloları temizler)
- `alembic/` — migration'lar; `scripts/` — veritabanı ve VAPID yardımcıları
- `docs/` — konu belgeleri (gözlemlenebilirlik, push, gerçek zamanlı sohbet, konum keşfi, güvenlik, yedek) ve `PRODUCT_ANALYSIS.md`

## Konvansiyonlar
- Ana domain modellerinde UUID birincil anahtar; CRUD ve servis katmanı ayrı.
- Şema değişikliği Alembic migration'ı ile yapılır; production veritabanına migration uygulamak kullanıcı kapısıdır (Karar Bekliyor).
- Operasyon logunda yalnız beyaz listedeki alanlar yazılır; yol, sorgu, başlık, gövde, token ve e-posta yazılmaz (`docs/observability.md`).
- Production güvenlik ayarları: `docs/security-checklist.md`.
- Repo herkese açık: `.env`, gerçek anahtar ve kimlik bilgisi commit edilmez; örnekler yer tutucu değerle yazılır.

## Dokümantasyon
- Canlı durum: `README.md` başındaki "Canlı Proje Özeti".
- İş analizi ve arşiv: `docs/PRODUCT_ANALYSIS.md`; teknik şartnameler: `docs/specs/`; kararlar: `docs/DECISIONS.md`.
