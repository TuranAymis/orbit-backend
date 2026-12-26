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
| 17.12.2026 | Grup galerisi dosyaları yerel diskte (`GALLERY_UPLOAD_DIR`), `LocalDiskStorage` sınırının arkasında; yetkili API rotasından sunulur | Ücretli servis ve dış hesap gerekmez, lokal kuralına uyar; açık URL yok | S3/R2 (ücretli/dış hesap), Postgres `bytea` | `docs/group-gallery.md`, issue #5 |
| 17.12.2026 | Görsel yükleme multipart değil ham istek gövdesi | `python-multipart` bağımlılığı eklenmez; gövde yetki kontrolünden sonra ve sınırlı okunur | `python-multipart` + `UploadFile` | `docs/group-gallery.md`, issue #5 |
| 17.12.2026 | Yüklemeyi etkin üyeler yapar; silmeyi yükleyen, grup sahibi/yöneticisi, gruba atanmış moderatör ve global `admin` yapar | Mevcut grup rolleriyle en dar yetki | Platform `moderator` rolüne silme hakkı (ürün kararı, açık) | `docs/group-gallery.md`, issue #5 |

TODO (Turan): "–" tarihli kararların tarihi repoda yazılı değil.

## Yayın hedefi (Turan'ın kararı, 15 Aralık 2026)

- **Karar:** Canlıya çıkan uygulama Turan'ın kendi sunucusunda Docker ile çalışır; veritabanı oradaki paylaşılan PostgreSQL 16'dır. Sunucu Aralık 2026'da kuruldu. Orbit henüz orada değil.
  - Neden: Bütün projeler için ortak kural. Yukarıdaki 14.12.2026 satırının "barındırma canlıya alırken seçilir" bölümünün yerine geçer.
  - Alternatif: Render, Fly.io ya da Railway; artık değerlendirilmiyor.
  - Kaynak: otonom-merkez `claude/ortak-kurallar.md`, "Lokal geliştirme ortamı".

## MVP kapsamı kararları (27 Aralık 2026)

- **Senin yerine karar:** MVP yalnız web'dir; mobil uygulama ve mobil push sonraya kalır.
  - Neden: Yazılı Web MVP listesinin kodu büyük ölçüde hazır; mobil push dış hesap ister.
  - Alternatif: Web ile mobili birlikte çıkarmak.

- **Senin yerine karar:** MVP'de ödeme ve satın alma ekranı yok; üyelik kodu silinmez, ekran gizlenir. Fiyat kararı verilmedi.
  - Neden: Gerçek ödeme lansmandan sonraya yazılı; ekrandaki fiyatlar ve özellikler gerçek değil.
  - Alternatif: Ekranı "yakında" etiketiyle göstermek.

- **Senin yerine karar:** Grubu yalnız yönetici, etkinliği yönetici ve atanmış moderatör açar; bugünkü davranış korunur.
  - Neden: Şikâyet ve engelleme yokken içerik denetimli kalır, ek iş istemez.
  - Alternatif: Her kullanıcının grup açması; şikâyet ve engelleme işini de getirir.

- **Senin yerine karar:** İlk tasarım kartı açılmaz.
  - Neden: Web ekranları kodlanmış; MVP yeni ekran istemiyor.
  - Alternatif: Bütün ekranları yeniden tasarlamak.

- **Senin yerine karar:** Galeri görselinden konum bilgisini temizleme MVP'ye girer.
  - Neden: Fotoğraftaki kesin konum grup üyelerine gidebilir.
  - Alternatif: Sınırı yalnız belgede bırakmak.

- **Senin yerine karar:** Genel ayar formu MVP'de gizlenir; ayarlar bildirim tercihleri ve uygulamayı kurmaktan oluşur.
  - Neden: Form kaydedemiyor ve değerlerini ürünün hiçbir yeri kullanmıyor; "Ghost Mode" gibi alanlar olmayan bir korumayı vaat ediyor. Kaydı düzeltmek bu vaadi gerçek yapmaz.
  - Alternatif: Alan adlarını düzeltip formu açık bırakmak; gizlilik, tema, dil ve e-posta davranışlarını da yazmayı gerektirir.

- **Senin yerine karar:** Koda yazılmış uydurma kişi, sayı, zaman ve çalışmayan denetimler kaldırılır; yerine yeni özellik yapılmaz.
  - Neden: Kullanıcı gerçek veriyle uydurmayı ayıramaz; kaldırmak en az iş isteyen ve geri alınabilen yoldur.
  - Alternatif: Takvim, beğeni, takipçi ve arama özelliklerini gerçekten yapmak.
