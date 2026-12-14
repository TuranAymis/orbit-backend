# Kararlar

Yalnız repoda yazılı ya da kodda/git geçmişinde görünen kararlar. Yeni teknik kararlar bu tabloya eklenir.

| Tarih | Karar | Neden | Alternatif | Kaynak |
| --- | --- | --- | --- | --- |
| – | FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL, Pydantic v2 | Modüler domain modelleri ve migration'lı ilişkisel şema | – | `requirements.txt`, `README.md` |
| – | JWT bearer kimlik doğrulama, bcrypt parola hash'i | Durumsuz API kimlik doğrulaması | – | `requirements.txt`, `app/core/security.py` |
| – | Ana modellerde UUID birincil anahtar; CRUD ve servis katmanı ayrı | Genişletilebilir yapı | – | `README.md` (Included Features), `app/crud/`, `app/services/` |
| – | Web, mobil ve backend aynı backend sözleşmelerini kullanır; mobil Expo ile | Tek sözleşme | – | `docs/PRODUCT_ANALYSIS.md` (kritik kararlar) |
| 10.07.2026 | GitHub Actions CI; 09.10.2026'dan beri Postgres 16 servisiyle API entegrasyon testleri | Gerçek veritabanıyla regresyon | Yalnız veritabanısız testler | commit `fdddd34`, `103d995`, `.github/workflows/ci.yml` |
| 16.10.2026 | Web Push için `pywebpush` + VAPID; anahtar yoksa push loglanır | Gerçek teslim; anahtarsız geliştirme | – | commit `823b535`, `.env.example`, `docs/push-notifications.md` |
| 02.12.2026 | Operasyon logu bağımlılıksız JSON; yalnız beyaz listedeki alanlar | Dış servis/hesap gerektirmeden gözlemlenebilirlik, kişisel veri yazmamak | Sentry (dış hesap) | PR #17, `app/core/operational_log.py`, `docs/observability.md` |
| – | Production'da güvenli varsayılanlar zorunlu (JWT anahtarı, DEBUG kapalı, açık CORS listesi) | Yanlış yapılandırmayla açılmayı engellemek | – | `docs/security-checklist.md` |
| 14.12.2026 | Geliştirme ve testler lokal Postgres'le: `docker compose up -d db` (postgres:16-alpine), testler ayrı `orbit_test` veritabanında. Production DB ve backend barındırma seçimi canlıya alırken Turan'la kararlaştırılır | Turan'ın tüm projeler için genel kuralı (14.12.2026): her proje lokalde çalışır, canlıda ne kullanılacağına canlıya alırken karar verilir | Geliştirmede bulut Postgres (Neon/Supabase) | `docs/LOCAL_DEV.md`, otonom-merkez `claude/ortak-kurallar.md`, PR #19 |

TODO (Turan): "–" tarihli kararların tarihi repoda yazılı değil. Backend hosting seçimi (Render / Fly.io / Railway) karar bekliyor.
