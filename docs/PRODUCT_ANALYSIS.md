# Orbit — Ürün Analizi ve Doküman Arşivi

> **Kaynak:** Notion "Orbit" → "İş Analizi ve Ürün Dokümanları" (`425165d9bca98141907bda9b5b2d8d15`). Ana sayfa: `337165d9bca980f1953cf3fb676a6f70`.
> **Arşiv tarihi:** 2026-12-02. Güncel bölümler 1 Aralık 2026 tarihli Notion sürümüne göre; alt belgeler Nisan–Kasım 2026 tarihlidir.
> **Repo notu:** Orbit ürünü üç repodan oluşur (`orbit-backend`, `orbit-web`, `orbit-mobile`). Bu ürün analizi, ürünün ana reposu olan `orbit-backend` içinde tutulur; web ve mobil için ayrı kopya gerekmez.
> **Kural:** Bu dosya ve `docs/specs/` yeni iş analizinin tek kaynağıdır. Notion sayfaları salt okunur arşiv olarak kalır.

## MVP kapsamı (27 Aralık 2026)

Hedef pazar global, ana dil İngilizce (ortak kural, 22 Aralık 2026). Platform web. Kaynak, aşağıdaki "Kapsam ve Test Planı" içindeki Web MVP, grup galerisi ve yayın hazırlığı maddeleridir. Yeni kullanıcı özelliği eklenmedi; var olan özellikler için düzeltmeler alındı: üyelik seviyesini ve ödeme durumunu sunucunun belirlemesi, satın alma ekranının ve kaydetmeyen ayar formunun gizlenmesi, koda yazılmış uydurma içeriğin kaldırılması ve galeri görselinden konum bilgisinin temizlenmesi. Bu bölüm ile aşağıdaki tarihsel bölümler çelişirse bu bölüm geçerlidir.

**MVP'de var:**
1. Kayıt, e-posta doğrulama, giriş ve çıkış.
2. Gruplar: listeleme, katılma, ayrılma, yönetici ile oluşturma, grup galerisi.
3. Etkinlikler: listeleme, katılma, ayrılma, yönetici ve atanmış moderatör ile oluşturma.
4. Keşfet: grup ve etkinlik akışı, konumla ya da şehirle yakındaki etkinlikler.
5. Grup sohbeti: gerçek zamanlı mesaj, yeniden bağlanma.
6. Bildirimler: uygulama içi liste, tercihler, web push.
7. Profil, rozetler ve bildirim ayarları.
8. PWA: kurulabilir uygulama, kayıtlı grup ve etkinlik verisi, katılma ve ayrılma kuyruğu.

**Kullanıcıya görünmeyen MVP işi:** CI kontrolleri ile elle başlatılan yayın kapısı ve kimlik taşımayan ürün analitiği.

**MVP'de yok:** Genel ayar formu (gizlilik, e-posta, tema, dil); mobil uygulama ve mobil push; ödeme, ücretli üyelik ve satın alma ekranı; kullanıcı galerisi; kullanıcıların kendi grubunu açması; arkadaşlık, kişisel takvim ve ilgi durumu; harita; şikâyet ve engelleme.

Kabul maddeleri: `docs/mvp/kabul.json`. Test paketi: `docs/mvp/TEST_PAKETI.md`. Görev durumu yalnız GitHub Projects'tedir.

## Notion ana sayfa özeti (1 Aralık 2026, arşiv)

- **Durum:** Testte; yayında değil. Son denetim 1 Aralık 2026.
- **Son Tamamlananlar:** Gamification ve rozet sistemi: backend hesaplama, profil görünümü ve 5 testin tamamı (27 Kasım); mobil offline senkronizasyon altyapısı ve Realm/SQLite tabanlı yerel veritabanı (9 Kasım); mobil giriş, grup, etkinlik ve sohbet akışları Expo Go'da kontrol edildi (kayıtlı test notu).
- **1 Aralık yerel kontrol:** web 270/270 test ve build geçti; backend veritabanısız 45 geçti, 63 atlandı; mobil tip kontrolü geçti. Web E2E'nin gerçek backend modu (54 test) ve veritabanlı backend testleri koşulmadı; yerine sahte API ile web mock E2E eklendi: 45 geçti, 9 atlandı (sohbet gerçek backend'de kalır). Grup galerisi kodu commit edilmedi.
- **Alınan kritik kararlar:** Backend, web ve mobil aynı backend sözleşmelerini kullanır; mobil Expo ile geliştirilir; web push ve konum tabanlı keşif kapsamdadır. Sıra: önce sahte veriyle doğrulanabilen işler, sonra canlı kapılar. Sahte test yayın, ödeme, migration, bildirim teslimatı veya fiziksel cihaz kanıtı sayılmaz.
- **Sıradaki işler:** Project Lab TODO, `[ORBIT] [02]`–`[14]`; `[ORBIT] [01]` (web POM ve smoke/regression) tamamlandı, DONE'a taşındı.
- **Senden beklenen:** ACTION REQUIRED 1 kart: `[ORBIT] [15]` gerçek cihazda web push ve VAPID testi (önce çalışan test ortamı hazırlanmalı).
- **Açık gerçek kapılar:** HTTPS'te gerçek konum izni; fiziksel telefonda mobil akış; Firebase/APNs ile mobil push; galeri depolaması ve silme rolleri; hata takibi ve analitik yaklaşımı; ödeme sağlayıcısı; production veritabanı, migration, backend ve web yayını.

---

## İş Analizi ve Ürün Dokümanları (Notion alt sayfası)

> Bu sayfa, ana proje sayfasındaki PWA, mobil, yol haritası, güncel durum ve analiz alt sayfalarını toplar.

### Kapsam ve Test Planı (1 Aralık 2026)

#### IN SCOPE

- Web MVP: kayıt ve e-posta doğrulama, giriş, gruplar, etkinlikler, konum dahil keşfet, sohbet, bildirimler, ayarlar, profil ve rozetler, PWA ve çevrimdışı kuyruk.
- Grup galerisi (yerelde, commit edilmemiş).
- Mobil MVP ve salt okunur Ayarlar adayı.
- Yayın hazırlığı: CI/CD kapısı, log ve hata takibi, analitik tanımı, production veritabanı, backend ve web yayını.

#### OUT OF SCOPE (şimdilik)

- Kullanıcı galerisi.
- Gerçek ödeme entegrasyonu (lansmandan sonra; `[ORBIT] [09]` yalnız sınır tasarımı).
- Mobilde ayar düzenleme.
- Be Ther analizindeki öneriler (kartı olmayan Backlog adayı fikirler).

#### POM planı (`[ORBIT] [01]`)

- `e2e/pages/` page object'ler; mevcut `e2e/helpers/auth.ts` yeniden kullanılır.
- `e2e/tests/smoke/` ve `e2e/tests/regression/`: mevcut 7 spec / 18 senaryo (3 Chromium projesiyle 54 test) taşınır, kopyalanmaz.
- `page.route` ile sentetik API; mock projesi backend kapalıyken koşar. Gerçek backend'li CI E2E akışı korunur.
- Hedef komutlar (henüz yok): `npx playwright test --grep @smoke` ve `npx playwright test --grep @regression`.

#### Yeni özellik için bitti şartı

- `getByRole` / `getByLabel`, gerekirse `data-testid`.
- Harici API'ler testte mock'lanır.
- Web E2E testi `@smoke` veya `@regression` etiketlidir.
- İlgili birim testi ve build geçer.

#### Diğer yüzeyler

- Backend: pytest. Entegrasyon testleri adında `test` geçen geçici bir veritabanı ister.
- Mobil: Playwright web testi yazılmaz. Öneri Jest (`jest-expo`) + React Native Testing Library ve Maestro; kurulu değil, yeni bağımlılık onayı gerekir.

Yerel ayrıntı: `ORBIT/docs/DECISIONS.md` ve `ORBIT/docs/specs/test-plan.md`.

### Tamamlanan İşler Arşivi (29 Ekim 2026 Öncesi)

Trello Project Lab panosunun DONE sütununda, son aktivitesi 29 Ekim 2026 öncesi olan 37 kart. Bu özet Trello'da arşivlenmeden önce yazılmıştır.

#### Faz 0
- [ORBIT][FAZ 0] Proje çalışma klasörünü oluştur
- [ORBIT][FAZ 0][BE] orbit-backend reposunu klonla ve bağımlılıkları kur
- [ORBIT][FAZ 0][BE] PostgreSQL ve backend ortam yapılandırmasını hazırla
- [ORBIT][FAZ 0][BE] Backend'i localde ayağa kaldır ve smoke test yap
- [ORBIT][FAZ 0][WEB] orbit-web reposunu klonla ve bağımlılıkları kur
- [ORBIT][FAZ 0][WEB] Frontend environment ve backend API bağlantısını yapılandır
- [ORBIT][FAZ 0][WEB] Web uygulamasını localde ayağa kaldır ve temel akışları doğrula
- [ORBIT][FAZ 0][BE][WEB] Local full-stack entegrasyon smoke testi yap

#### Faz 1
- [ORBIT][FAZ 1][BE] Email doğrulamalı kullanıcı kayıt akışını geliştir
- [ORBIT][FAZ 1][BE] Yasaklı üye gruba yeniden katılabiliyor; üye sayısı pending/banned'ı sayıyor
- [ORBIT][FAZ 1][BE][WEB] Frontend-backend API contract drift problemlerini temizle
- [ORBIT][FAZ 1][BE][WEB] MVP ana kullanıcı yolculuğu regression testlerini tamamla
- [ORBIT][FAZ 1][BE][WEB] Role ve scoped moderator yetkilerini uçtan uca doğrula
- [ORBIT][FAZ 1][WEB] Auth lifecycle ve protected route akışını sağlamlaştır
- [ORBIT][FAZ 1][WEB] Discover ekranını hata toleranslı hale getir
- [ORBIT][FAZ 1][WEB] Join/Leave sonrası state ve cache senkronizasyonunu düzelt
- [ORBIT][FAZ 1][WEB] Kayıt ve email doğrulama ekranlarını geliştir
- [ORBIT][FAZ 1][WEB] Mutation feedback ve hata UX'ini standardize et
- [ORBIT][FAZ 1][BE] Moderatör atanmadığı gruptaki etkinliği güncelleyebiliyor (yetki kapsamı hatası)
- [ORBIT][FAZ 1][WEB] Bildirimlerde okundu durumu yenilemede kayboluyor, profil güncelleme alan adı uyuşmuyor
- [ORBIT][FAZ 1][WEB] Gruptan ayrılma backend'e bağlı değil (leaveGroup hata fırlatıyor)
- [ORBIT][FAZ 1][BE][WEB] Chat HTTP sözleşmesi uyumsuz: web message gönderiyor, backend content bekliyor
- [ORBIT][FAZ 1][BE] Seed demo grup görselleri geçersiz (dosya adı, URL değil)
- [ORBIT][FAZ 1][WEB] Hesap doğrulama yanlış uca istek atıyordu (/auth/verify → 404): kayıt tamamlanamıyordu

#### Faz 2
- [ORBIT][FAZ 2][WEB] Chat varsayılan kanalı üye olunmayan gruba 403 veriyor
- [ORBIT][FAZ 2][BE] Chat altyapısını gerçek zamanlı iletişime geçir
- [ORBIT][FAZ 2][WEB] Gerçek zamanlı chat deneyimini frontend'e entegre et
- [ORBIT][FAZ 2][WEB] Konum tabanlı etkinlik ve grup keşif deneyimini geliştir
- [ORBIT][FAZ 2][WEB] İşlevi olmayan buton, filtre ve ölü dosyaları bağla ya da kaldır

#### Faz 3
- [ORBIT][FAZ 3][BE] Backend otomasyon test kapsamını güçlendir
- [ORBIT][FAZ 3][BE] Database backup ve restore prosedürünü oluştur
- [ORBIT][FAZ 3][BE][WEB] Production security hardening yap
- [ORBIT][FAZ 3][WEB] Frontend otomasyon test kapsamını güçlendir
- [ORBIT][FAZ 3][BE][WEB] Bağımsız kod incelemesi (Codex) bulguları düzeltildi + test altyapısı sağlamlaştırıldı

#### Faz 4
- [ORBIT][FAZ 4][BE][WEB] Chat mute ve bildirim susturma özelliğini geliştir
- [ORBIT][FAZ 4][WEB] IndexedDB tabanlı offline veri erişimini geliştir
- [ORBIT][FAZ 4][WEB] Offline işlem kuyruğu ve Background Sync geliştir

---

## Güncel Durum — 12.11.2026 (tarihsel kayıt)

> 12 Kasım 2026 tarihlidir. Trello ve Notion tabanlı eski akışa ait ifadeler olduğu gibi korunmuştur.

Callout: Orbit: yerel sosyal topluluk ve etkinlik platformu (gruplar, etkinlikler, keşif, sohbet, bildirimler, üyelik). Web MVP çalışıyor; production kararı ve mobil temel senin cevabını bekliyor.

### Teknik

- Repolar: `orbit-backend` (FastAPI, SQLAlchemy 2, Alembic, PostgreSQL) ve `orbit-web` (React 18, TypeScript, Vite, TanStack Query)
- WebSocket sohbet, kurulabilir PWA, e-posta doğrulamalı kayıt
- Mobil: `ORBIT/mobile` klasöründe MVP (3.11.2026 commit'leri): kimlik doğrulama, gruplar, etkinlikler, keşif, sohbet, profil ekranları ve çevrimdışı kuyruk
- Backend ve web'de commit edilmemiş değişiklikler var (12.11.2026 kontrolü)

### Tamamlananlar (son dönem)

- Rozet sistemi: `user_badges` tablosu, kural listesi (ilk grup, ilk etkinlik, ilk mesaj, profil tamam), `GET /users/me/badges`, profilde rozet listesi; aynı rozet iki kez verilmez
- Gerçek Web Push altyapısı: `pywebpush` + VAPID, iptal edilen abonelikler otomatik siliniyor, hatalar ana işlemi bloklamıyor, anahtar üretme scripti
- Sohbet sabit yükseklik düzeltmesi, PWA, web push arayüzü

### Kalite

| Kontrol | Sonuç |
| --- | --- |
| Backend testleri (gerçek Postgres) | 78 yeşil |
| Web testleri | 258 yeşil |
| CI (iki repo) | Yeşil |

### Trello durumu (tarihsel)

| Liste | Kart |
| --- | --- |
| DONE | 36 (16.10) |
| MANUAL TEST | 3 (VAPID kartı dahil) |
| REJECTED FROM TEST | 2 |
| NEED ANSWER | 9 |
| IN PROGRESS | 0 |
| Backlog | 6 (16.10) |

### Senin kontrolünü bekleyenler

- [ ] (12.11) Discover konum izni (izin ver / reddet) ve Gamification: Trello MANUAL TEST

_Aşağıdaki 16.10 maddeleri 12.11'de doğrulanmadı._

- [ ] Web push (#133) ve push altyapısı (#132): VAPID anahtarı üretip backend `.env`'ine koy, gerçek bildirim dene
- [ ] PWA kurulum ve çevrimdışı (#150), chat kaydırma (#524), rozetlerin profil görünümü (#153)

### Senden gelecek kararlar (NEED ANSWER)

12.11.2026 itibarıyla Trello NEED ANSWER'da 9 ORBIT kartı var: premium ödeme akışı (ödeme işleri v1.2'ye ertelendi; Backlog'a alınmalı), production backend deployment, production PostgreSQL, analitik, CI/CD, loglama ve monitoring, release readiness, production web deployment ve domain, native push (FCM).

- Backend hosting: Render, Fly.io veya Railway (#137) — DB, CI/CD ve domain kartlarını belirler
- Production PostgreSQL (#138), CI/CD (#139), web deploy ve domain (#145)
- Hata takibi: Sentry mi, bağımlılıksız log mu (#143); analitik yaklaşımı (#146)
- Mobil teknik temel (#135) — mobil ekranlar (#136) bunu bekliyor
- Production release readiness (#147) yukarıdakilere bağlı

### Uyarılar

- Rozet migration'ı (`b5c6d7e8f901`) hiçbir veritabanına uygulanmadı; canlıya almadan önce uygulanmalı (16.10 notu, doğrulanmadı)
- Grup galerisi, mobil offline ve FCM kartları Backlog'da

---

## Orbit PWA — Teknik ve Vizyon Dokümanı (Notion `2b9165d9bca9801cb031ca7f3e2c2ad1`, 3 Nisan 2026)

🚀 Orbit PWA Projesi Versiyon 1: Teknik ve Vizyon Dokümanı

### 1. Proje Özeti

Orbit PWA, yerel, hobi ve küçük topluluk gruplarını dijital olarak birleştiren, topluluk odaklı bir Progressive Web Uygulaması (PWA)'dır. Uygulama, real-time iletişim, kapsamlı etkinlik yönetimi ve güçlü çevrimdışı yetenekler sunarak toplulukların dijital ortamda gelişmesini hedefler.

- Vizyon: Topluluğun teknolojiyle buluştuğu modern bir platform yaratarak gerçek dünya bağlantılarını kolaylaştırmak.
- Temel Fark: Yüksek performanslı, real-time iletişim için Socket.IO ve çevrimdışı veri erişimi için IndexedDB kullanan tam özellikli bir PWA olmasıdır.

### 2. Teknik Mimari (Tech Stack)

Orbit PWA, ölçeklenebilirlik, performans ve geliştirici verimliliği sağlamak için modern bir JavaScript yığını kullanmaktadır.

#### 2.1. Uygulama Katmanları

| Katman | Teknoloji | Rolü |
| --- | --- | --- |
| Ön Uç (Frontend) | React | Bileşen tabanlı, dinamik ve hızlı kullanıcı arayüzü geliştirme. |
| Arka Uç (Backend) | Node.js + Express.js | Yüksek G/Ç performansı sunan, RESTful API uç noktaları için temel sunucu katmanı. |
| Gerçek Zamanlı İletişim | Socket.IO | WebSocket'a dayalı çift yönlü iletişim katmanı. Grup sohbetlerini ve anlık bildirimleri yönetir. |
| Veritabanı (DB) | PostgreSQL | Güvenilir, ölçeklenebilir ilişkisel veri yönetimi. Coğrafi sorgular için PostGIS desteği potansiyeli. |

#### 2.2. PWA Çevrimdışı ve Önbellekleme Stratejisi

PWA'nın çevrimdışı deneyimi, Service Worker'ın iki farklı önbellekleme mekanizması kullanılarak sağlanır:

- Cache API: Uygulamanın statik dosyalarını (App Shell) önbelleğe alarak hızlı yükleme ve çevrimdışı arayüz sağlar.
- IndexedDB: Sohbet geçmişleri, etkinlik listeleri ve profil verileri gibi yapılandırılmış dinamik uygulama verilerini istemci tarafında depolayarak çevrimdışı okuma ve senkronizasyon sağlar.

#### 3. Çekirdek Özellikler

| Özellik | Açıklama | Teknoloji Desteği |
| --- | --- | --- |
| Grup Sohbeti + Mute | Gruplar arasında anlık mesajlaşma. Socket.IO sayesinde gecikmesiz iletişim. | Socket.IO, React |
| Etkinlik Yönetimi | Etkinlik oluşturma ve katılma; her etkinlik bir alt grup olarak işlev görür. | PostgreSQL, React |
| PWA Modu | Çevrimdışı erişim ve cihazlara yüklenebilir web uygulaması. | Service Worker, IndexedDB, Cache API |
| Üyelik Yönetimi | Ücretsiz ve Ücretli üyelik seviyeleri, Node.js arka plan işleri ile süre takibi. | Node.js, PostgreSQL |
| Kullanıcı/Grup Galerisi | Gruplara özel fotoğraf ve içerik paylaşımı. | PostgreSQL, React |

#### 4. Ana Sistem Akışları

##### 4.1. Gerçek Zamanlı Sohbet Akışı

- Bağlantı: Kullanıcı oturum açtığında, React istemcisi Socket.IO ile Node.js sunucusuna bir bağlantı kurar.
- İletim: Kullanıcı mesajı gönderir. Mesaj, Socket.IO kanalı üzerinden anında Node.js sunucusuna ulaşır.
- Depolama ve Yayın: Sunucu, mesajı PostgreSQL'e kaydeder ve ardından aynı gruptaki tüm bağlı istemcilere Socket.IO aracılığıyla yayınlar.

##### 4.2. PWA Çevrimdışı Veri Yönetimi

- Veri Önbellekleme: Uygulama online iken indirilen sohbet geçmişleri ve etkinlik listeleri, IndexedDB'ye yazılır.
- Çevrimdışı Okuma: İnternet bağlantısı kesildiğinde, Service Worker isteği keser ve uygulama verileri doğrudan IndexedDB'den okunarak kullanıcıya gösterilir.
- Çevrimdışı Yazma (Gelecek): Kullanıcı çevrimdışı iken bir mesaj gönderirse, mesaj yerel olarak IndexedDB'ye kaydedilir ve bağlantı geri geldiğinde sunucuya senkronize edilmek üzere kuyruğa alınır (Background Sync).

#### 5. Veritabanı Şeması (PostgreSQL)

Veri tutarlılığını ve ölçeklenebilirliği sağlamak için ilişkisel bir model kullanılacaktır.

| Ana Tablolar | Kullanım Amacı |
| --- | --- |
| users | Kimlik doğrulama (bcrypt), profil bilgileri, temel üyelik seviyesi. |
| groups | Grup detayları, açıklaması. |
| memberships | Kullanıcı-Grup ilişkisi (Foreign Key), üyelik durumu. |
| payments | Ücretli üyelik işlemleri, onay durumu, başlangıç/bitiş tarihleri. |
| events | Etkinlik adı, zamanı, konumu, ilişkili olduğu grup. (Gelecekte PostGIS entegrasyonu için coğrafi veri tipi). |
| chats | Sohbet mesajları, gönderen, ilişkili olduğu grup/etkinlik, zaman damgası. |

#### 6. Gelecek Geliştirmeler (Versiyon 2+)

- Otomatik Ödeme Entegrasyonu: Stripe/PayPal API'ları ile Node.js üzerinden otomatik abonelik yönetimi.
- Harita Tabanlı Keşif: PostgreSQL/PostGIS kullanarak konum tabanlı etkinlik ve grup arama.
- Gamified Rozetler: Kullanıcı aktivitesini izlemek ve rozet kazanım mantığını Node.js arka plan işlerinde uygulamak.
- Push Bildirimleri: Service Worker ve Socket.IO kullanarak tarayıcı bildirimlerini etkinleştirmek.

---

## Orbit Mobile — Teknik Analiz Dokümanı (Notion `2b9165d9bca98041b245ecc87431e27c`, 3 Nisan 2026)

📱 Orbit Mobile Projesi Versiyon 1: Teknik Analiz Dokümanı

### 1. Proje Özeti ve Vizyon

Orbit Mobile, küçük topluluk gruplarını birbirine bağlayan, gerçek zamanlı iletişim ve yerel veri depolama yeteneklerine sahip bir mobil uygulamadır.

- Vizyon: Kullanıcılara çevrimdışı destek, anlık bildirimler ve cihazın doğal özelliklerine (kamera, GPS) erişim sunan, yüksek performanslı ve doğal (native) bir mobil deneyim sağlamak.
- Platformlar: iOS ve Android.
- Temel Fark: PWA yerine, doğal mobil uygulama performansı ve Realm/SQLite ile yönetilen yerel, yapılandırılmış veri depolama kullanımıdır.

### 2. Teknik Mimari (Tech Stack)

Orbit Mobile, mevcut arka uç kararlarını koruyarak, ön uçta en iyi mobil performansı ve geliştirme verimliliğini sağlayacak modern bir yığın kullanır.

#### 2.1. Uygulama Katmanları

| Katman | Teknoloji | Seçim Gerekçesi |
| --- | --- | --- |
| Mobil Çerçeve | React Native | Tek bir kod tabanından doğal iOS ve Android uygulamaları oluşturmak için. |
| Durum Yönetimi | Redux Toolkit (RTK Query) | API veri önbellekleme, yükleme durumları ve karmaşık global durum yönetimi için. |
| Real-Time İletişim | Socket.IO (İstemci) | Node.js sunucusu ile real-time sohbet ve anlık güncellemeler için güvenilir protokol. |
| Navigasyon | React Navigation | Mobil uygulamaya özgü (Stack, Tab, Drawer) navigasyon akışları için endüstri standardı çözüm. |
| Arka Uç (Backend) | Node.js + Express.js | Aynı RESTful API ve Socket.IO sunucusu. |
| Veritabanı | PostgreSQL | Ölçeklenebilir, güvenilir ilişkisel veri depolama. |

#### 2.2. Yerel Depolama ve Native Hizmetler

| Bileşen | Teknoloji | Rolü |
| --- | --- | --- |
| Yerel Veri Depolama | Realm (veya SQLite) | IndexedDB'nin yerini alır. Sohbet geçmişleri ve etkinlik verileri gibi büyük, yapılandırılmış verileri cihazda depolama ve sorgulama. |
| Basit Veri Depolama | AsyncStorage | Kullanıcı oturum bilgileri (JWT), ayarlar ve küçük yapılandırılmamış veriler için hızlı erişim. |
| Push Bildirimleri | Firebase Cloud Messaging (FCM) | Uygulama kapalıyken bile anlık, platformlar arası (iOS/Android) bildirimler göndermek için. |
| Arka Plan İşlemleri | React Native Native Modülleri | Çevrimdışı senkronizasyon (mesaj gönderimi) ve lokasyon takibi gibi native arka plan görevlerini yönetmek için. |

#### 3. Çekirdek Özellikler ve Uygulama Akışı

##### 3.1. Gerçek Zamanlı Sohbet Akışı

- Bağlantı: React Native uygulaması oturum açtıktan sonra Socket.IO istemcisi ile Node.js sunucusuna bağlanır.
- Mesaj Gönderme: Kullanıcı mesaj gönderir. RN uygulaması mesajı Socket.IO üzerinden sunucuya iletir.
- Depolama ve Senkronizasyon: Sunucu mesajı PostgreSQL'e kaydeder.
- Alım: Sunucu, mesajı ilgili tüm kullanıcılara Socket.IO üzerinden anında yayınlar. Alıcılar, mesajı aldıktan sonra hızlı erişim için yerel Realm/SQLite veritabanına kaydeder.

##### 3.2. Çevrimdışı ve Yerel Veri Yönetimi

Mobil uygulama, internet bağlantısı olmadan bile temel işlevselliği koruyacaktır:

- Veri Senkronizasyonu: Uygulama açıldığında veya bağlantı kurulduğunda, RTK Query ve özel senkronizasyon mantığı ile sunucudaki yeni veriler cihazdaki Realm/SQLite veritabanına indirilir.
- Çevrimdışı Okuma: İnternet yokken, kullanıcı sohbet geçmişleri, etkinlik listeleri ve profil bilgilerini doğrudan Realm/SQLite'dan okur.
- Çevrimdışı Yazma (Gelecek): Kullanıcı çevrimdışıyken gönderilen mesajlar veya oluşturulan etkinlikler yerel Realm/SQLite'a kaydedilir ve bağlantı geri geldiğinde Native Modüller aracılığıyla sunucuya otomatik olarak gönderilir.

#### 4. Geliştirme ve Ölçeklenebilirlik

- Geliştirici Verimliliği: Redux Toolkit ve React Native'in tek kod tabanı, yeni özelliklerin hızla prototiplenmesini ve hem iOS hem de Android'de aynı anda dağıtılmasını sağlar.
- Performans: Realm/SQLite kullanımı, ağ gecikmesini ortadan kaldırarak ve verileri doğrudan cihazdan okuyarak sohbet geçmişi yükleme hızını önemli ölçüde artırır.
- Ölçeklenebilirlik: Node.js ve PostgreSQL mimarisi, yüksek eş zamanlı kullanıcı yüklerini (özellikle real-time sohbet trafiğini) yönetme yeteneğini korur.

#### 5. Veritabanı Şeması (PostgreSQL)

Şema yapısı, önceki kararlardaki gibi ilişkisel ve tutarlı kalır:

| Ana Tablolar | Kullanım Amacı |
| --- | --- |
| users | Kimlik doğrulama, profil verileri. |
| groups | Grup detayları, açıklaması. |
| memberships | Kullanıcı-Grup ilişkisi, üyelik durumu. |
| payments | Ücretli üyelik işlemleri. |
| events | Etkinlik adı, zamanı, konumu (Coğrafi sorgular için PostGIS). |
| chats | Sohbet mesajları, gönderen, zaman damgası. |

---

## Cursor Code Review Feedback (Notion `337165d9bca98096beb9fe985aa3438a`, 3 Nisan 2026)

### Findings

- **Medium — Retry flows won't show loading state after first fetch.** The query-backed hooks expose `isLoading` only, and UI screens key their skeletons/error transitions off that flag. In TanStack Query v5, `isLoading` is only true for the initial load; refetches are `isFetching`. That means pressing Retry can keep stale error/content visible with no loading feedback, which is a UX regression from the old manual `setIsLoading(true)` behavior.
  - `useDiscoverFeed.ts` (Lines 24-46): `useQuery({ queryKey: orbitQueryKeys.discover.feed, queryFn: getDiscoverFeed })`; `isLoading: query.isLoading`.
  - `DiscoverPage.tsx` (Lines 200-208): skeleton/error/content branches keyed on `isLoading`, `error`, `activeTab`.
- **Low — Accidental duplicate page file in `src/pages/discover`.** `DiscoverPage 2.tsx` appears to be an older alternate implementation. It compiles and passes today, but it increases maintenance risk and can confuse imports/reviews.

### Open Questions / Assumptions

- Intended UX is to show some loading affordance on Retry/manual refresh, not only on first page load.
- `DiscoverPage 2.tsx` is unintentional and not needed for an experiment.

### Secondary Notes

- Good direction overall: the React Query migration is consistent across features, optimistic updates are implemented thoughtfully, and notification tests cover key happy paths.
- Validation run: `npm run build` (passes); targeted vitest suites for changed areas (all pass, including notification/query/discover/events tests).

Follow-up suggested: normalize hook APIs around `isPendingLoad`/`isRefreshing` (or expose `isFetching`) and remove/archive the duplicate discover page file.

---

## 06-04-2026 Güncel Durum (Notion `33a165d9bca980df908fe1b9b391756a`)

Alt sayfalar: Backend ve Frontend (aşağıda).

### Backend denetimi (Notion `33a165d9bca980efac4ef13d90c57cbe`, 6 Nisan 2026)

# 🔎 Projenin Gerçek Durumu (Net Özet)

Rapordan çıkan kritik noktalar:

#### ✅ Sağlam olanlar (dokunma)

- Auth flow (login + /users/me) çalışıyor
- Role + membership ayrımı doğru kurulmuş
- Groups / Events CRUD + permission backend tarafında sağlam
- Chat backend doğru (ama frontend uyumsuz)
- Notifications backend doğru (ama frontend uyumsuz)
- Settings / Profile / Membership stabil
- Discover doğru yaklaşım (backend endpoint yok → doğru karar)

👉 Yani backend mimari olarak **çok iyi noktada**

#### ⚠️ Gerçek Problemler (bunlar çözülmeli)

##### 1. 🔴 Chat CONTRACT DRIFT

> En kritik problem

Backend: `content`, `user_id`, `username`
Frontend: `message`, `sender_id`

👉 Bu direkt kırık

##### 2. 🟠 Notifications CONTRACT DRIFT

Backend: `created_at`, `is_read`, `related_entity_type`
Frontend: `createdAt`, `isRead`, `relatedEntityType`

👉 Mapper yanlış → UI bug riski

##### 3. 🟡 Auth küçük mismatch

Frontend: `expires_in` bekliyor. Backend: dönmüyor.

👉 Büyük problem değil ama temizlenmeli

##### 4. 🟡 Moderator UX vs Backend Auth mismatch

Frontend: moderator → her yerde event create butonu görür. Backend: sadece assigned group için izin verir.

👉 UX problem (bug değil ama kötü deneyim)

#### 🎯 Sana Net Yol Haritası

1. **Chat fix (EN KRİTİK)** — Frontend'i backend'e uydur
2. **Notifications mapper fix** — snake_case → camelCase mapping düzelt
3. **Auth cleanup** — expires_in kaldır veya optional yap
4. **Moderator UX iyileştirme** (opsiyonel ama iyi olur)

#### Backend agent prompt (güncel durum + fix stratejisi)

Özet: Backend genel olarak stabil. Sorunlar: (1) Chat sözleşme sapması (`content/user_id/username` vs `message/sender_id`), (2) Bildirim alan adı sapması (snake_case vs camelCase), (3) Auth `expires_in` uyuşmazlığı. Önerilen strateji: önce chat ve bildirim düzeltmesi, ardından auth temizliği. Tam prompt metni Notion kaynağında kalır; kodla ilgili karar, kabul ölçütleri ve test kapsamı bu dosyanın yol haritası bölümlerinde tutulur.

Not: Bu alt sayfanın içeriği, ajan prompt'larıyla birlikte yazılmış bir denetim notudur; prompt'un tam metni arşive alınmadı (kod içeren yönergeler). Yol haritası ve sözleşme kararları yukarıdaki maddelerde korunmuştur.

### Frontend denetimi (Notion `33a165d9bca980fe8d9bc07ebd042119`, 6 Nisan 2026)

**Kritik bulgu (ürün hatasının kaynağı):** Backend `image_url` döndürürken frontend `cover_image_url` bekliyordu; ayrıca frontend `{ items: [...] }` sarmalayıcı bekliyordu, backend düz liste döndürüyordu. Sonuç: "Gruplar ve etkinlikler görünmüyor" hatası (boş liste / görsel eksik).

Önerilen düzeltme yönü (kabul ölçütleri):
- Grup ve etkinlik eşlemesi (mapper): backend `image_url` → istemci `imageUrl`; `starts_at` → `startsAt`; `ends_at` → `endsAt`; `group_id` → `groupId`.
- Liste yanıtı normalizasyonu: düz dizi ve `items` sarmalayıcısı ikisi de kabul edilir; eşleme dışında boş liste dönmez.
- Opsiyonel alanlar eksikse render engellenmez (`imageUrl ?? varsayılan`).
- Kabul: Kadıköy ve Maltepe grupları ve etkinlikler görünür; görseller render olur; veri varken boş durum gösterilmez; testler geçer.

Not: Bu alt sayfanın içeriği, ajan prompt'larıyla birlikte yazılmış bir denetim notudur; kod içeren prompt metinleri arşive alınmadı. Yukarıdaki kabul ölçütleri ve düzeltme yönü korunmuştur.

---

## Yol Haritası | 07-04-2026 (Notion `33a165d9bca980e8bc16fa62578e3f80`)

Aşağıdaki yol haritası, önce proje eksiklerini kapatıp sonra seçilen yönü güçlendirecek şekilde kurulmuştur. Hedef mimari: web tarafında Socket.IO + PWA offline, mobilde React Native + RTK Query + yerel depolama + FCM.

### Önceliklendirme mantığı

Sıra: 1) temel ürün açıklarını kapat, 2) veri ve senkronizasyon güvenini sağla, 3) real-time ve discover deneyimini oturt, 4) büyüme ve farklılaştırıcı özellikleri ekle.

### Faz 0 — Ürün omurgasını sağlamlaştır

#### 0.1 Auth ve üyelik akışını tam kapat

- Backend — DONE: register endpoint; verification code üretimi ve saklama; mail gönderim servisi; verify account endpoint; login sırasında `is_verified` kontrolü; code expiry / resend / rate limit; audit log.
- Frontend web — DONE: register form; kod doğrulama ekranı; "mail tekrar gönder" akışı; inactive hesapta net hata mesajı.
- Mobil: aynı akışın native ekranları; deep link ile doğrulama açılabiliyorsa bonus.
- Neden önce? Kimlik akışı kırık ya da eksik olan sosyal platform büyümez.

#### 0.2 State sync ve mutation güveni

- Frontend web — DONE: query invalidation standardı; optimistic update stratejisi; `membership`, `event attendance`, `chat unread` için tek tip cache key yapısı; stale local state temizliği; action sonrası toast + loading + rollback.
- Mobil: RTK Query cache invalidation; ekran geri dönünce stale state refresh; offline queue varsa conflict handling.
- Backend — DONE: mutation response'larını tutarlı hale getir; join/leave sonrası dönen payload'larda güncel membership state ver; idempotent join/leave endpoint'leri.
- Öncelik: Çok yüksek. Alan: ağırlıklı frontend, ama backend contract desteği şart.

#### 0.3 Discover için backend-first yapı

- Backend — DONE: `/discover` endpoint; birleşik akış (trending groups, upcoming events, nearby events, new groups); pagination; ranking parametreleri; filtreleme (kategori, şehir, tarih, ücretli/ücretsiz).
- Frontend web — DONE: tek discover page data contract; section-based render; skeleton/loading/error state.
- Mobil: aynı discover contract'ını kullanan native ekran; infinite scroll.
- Öncelik: Çok yüksek. Alan: önce backend, sonra web + mobil.

### Faz 1 — Gerçek zamanlı yapıyı hayata geçir

#### 1.1 Chat'i polling'den çıkar

- Backend — DONE: Socket.IO gateway / namespace / room yapısı; group room ve event room mantığı; auth middleware; message persist + emit akışı; ack mekanizması; reconnect sonrası missed messages sync.
- Frontend web — DONE: socket connection manager; room join/leave; new message append; typing indicator; connection state UI.
- Mobil: socket lifecycle management; app foreground/background davranışı; yeni mesajı local DB'ye yazma.
- Öncelik: Çok yüksek. Alan: backend + web + mobil birlikte.

#### 1.2 Read receipt, unread count, mute

- Backend — DONE: `last_read_at` veya per-room read marker; unread count hesaplama; mute preference saklama; notification eligibility mantığı.
- Frontend web / Mobil — DONE web: unread badge; mute toggle; read state indicator; mention highlight.
- Öncelik: Yüksek. Alan: backend ağırlıklı, UI iki tarafta.

### Faz 2 — Offline ve senkronizasyonu gerçek özellik yap

#### 2.1 Offline read stabilizasyonu

- Frontend web: IndexedDB schema netleştir; groups/events/chats için versiyonlu storage; stale-while-revalidate davranışı.
- Mobil: Realm/SQLite tablo/model standardı; sync timestamp; delta sync.
- Backend: incremental sync endpoint'leri; `updated_after` tabanlı veri çekme.
- Öncelik: Yüksek. Alan: web + mobil, ama backend desteği şart.

#### 2.2 Offline write queue

- Backend: idempotency key destekli message/event creation; duplicate request handling.
- Frontend web: offline action queue; pending/sent/failed state; reconnect flush.
- Mobil: native queue + retry policy; background sync entegrasyonu.
- Öncelik: Orta-yüksek. Alan: tüm katmanlar.

### Faz 3 — Etkinlik ve topluluk ürününü keskinleştir

#### 3.1 Event attendance sistemi

- Backend: event participants endpoint; RSVP durumları (going / interested / not going); capacity limit; waitlist; organizer permissions.
- Frontend web: katılım butonları; attendee list; capacity progress.
- Mobil: native RSVP akışı; takvime ekle.
- Öncelik: Yüksek. Alan: backend + web + mobil.

#### 3.2 Group lifecycle ve moderasyon

- Backend: join request / approval; member roles; report system; content moderation hooks; group visibility (public/private/hidden).
- Frontend web: moderasyon paneli; member management; approval queue.
- Mobil: temel moderasyon işlemleri; raporlama.
- Öncelik: Yüksek. Alan: backend önce, sonra arayüzler.

#### 3.3 Kullanıcı ve grup galerisi

- Backend: media upload pipeline; resize/compression; access control; image moderation opsiyonu.
- Frontend web / Mobil: upload UI; gallery grid; event/group bazlı medya ayrımı.
- Öncelik: Orta. Alan: tam katman.

### Faz 4 — Keşif ve lokasyon tabanlı büyüme

#### 4.1 Harita tabanlı keşif

- Backend: PostGIS kurulumu; event location geometry; radius search; bbox query; yakın etkinlikler endpoint'i.
- Frontend web: harita ekranı; marker + bottom sheet; filtreler.
- Mobil: native map screen; device GPS izinleri; yakındaki etkinlik önerileri.
- Öncelik: Orta-yüksek. Alan: önce backend, sonra iki istemci.

#### 4.2 Kişiselleştirilmiş öneri

- Backend: basit recommendation scoring (katıldığı grup türleri, katıldığı etkinlik saatleri, lokasyon yakınlığı, popülerlik); recommendation endpoint.
- Frontend web / Mobil: "sana uygun etkinlikler"; "katıldığın gruplara benzer".
- Öncelik: Orta. Alan: backend ağırlıklı.

### Faz 5 — Bildirim ve geri çağırma mekanizması

#### 5.1 Notification merkezi

- Backend: notification table; template sistemi; event reminder job; mention / join request / approval / message notification.
- Frontend web: notification inbox; read/unread; browser push permission akışı.
- Mobil: FCM token registration; push open deep links; in-app inbox.
- Öncelik: Yüksek. Alan: backend + mobil + web.

### Faz 6 — Üyelik ve para kazanma

#### 6.1 Membership tiers

- Backend: feature gating; plan rules; membership expiry; payment webhook handling.
- Frontend web: pricing page; paywall bileşenleri; üyelik durumu ekranı.
- Mobil: üyelik görünürlüğü; premium badge / locked feature UI.
- Öncelik: Orta. Alan: önce backend, sonra web, sonra mobil.

#### 6.2 Organizer monetization (daha sonra)

- Ücretli etkinlik; sponsorlu grup; öne çıkan etkinlikler.
- Backend: ödeme akışları; organizer payout kurgusu; event pricing.
- Frontend web / Mobil: satın alma akışı; premium event badge.
- Öncelik: Orta-düşük, ama büyüme sonrası değerli.

### Faz 7 — Fark yaratacak özellikler

#### 7.1 Rozetler ve itibar sistemi

- Backend: activity tracking; badge rule engine; reputation score.
- Frontend web / Mobil: profil rozetleri; aktif üye görünürlüğü; organizer trust score.
- Öncelik: Orta-düşük.

#### 7.2 Safety ve trust katmanı

- Backend: report, block, mute; organizer verification; suspicious activity flags.
- Frontend web / Mobil: kullanıcı engelleme; raporlama nedenleri; güvenlik bilgileri.
- Öncelik: Orta.

### Alan bazlı net dağılım

- **Önce backend'de:** auth verification akışı; discover endpoint; real-time socket altyapısı; chat unread / mute / read marker; incremental sync endpoint'leri; notification sistemi; event attendance modeli; moderasyon / raporlama / rol sistemi; PostGIS ve lokasyon sorguları; ödeme ve üyelik kural motoru.
- **Önce frontend web'de:** auth ekranları; state sync düzeltmeleri; discover page; socket client entegrasyonu; offline IndexedDB stratejisi; notification center; moderasyon paneli; harita ekranı; üyelik/premium UI.
- **Önce mobilde:** register/verify/login native akışı; RTK Query invalidation düzeni; socket lifecycle; local DB sync; push notification entegrasyonu; discover native ekranları; harita + GPS; offline queue.

### Sprint önerisi

- Sprint 1: Auth verification; State sync fix; Join/leave contract cleanup.
- Sprint 2: Discover backend + discover UI; Event attendance temel akışı.
- Sprint 3: Socket.IO real-time chat; unread/mute/read receipt.
- Sprint 4: Notification center + mobile push; offline read stabilization.
- Sprint 5: Map discovery + PostGIS; recommendation basics.
- Sprint 6: Moderation + trust; gallery/media; premium membership foundations.

### En kritik karar

Önce eksik temel sistemleri kapat, sonra farklılaştırıcı feature ekle. Sıralama: auth + sync + discover + realtime; bunlardan önce rozet, ödeme, gelişmiş sosyal özellikler eklenmez.

---

## Eylül 2026 (Notion `3d0165d9bca9801a8d4fff8e180a6399`)

> Bu sayfanın içeriği Notion'da bir dosya eki olarak tutulur (`orbit-urun-strateji-ve-is-plani.md`). Dosya, Notion API'sinde satır içi metin olarak gelmediği için bu arşive gömülmedi. Dosyanın tam içeriği Notion sayfasından indirilip `docs/` altına eklenmelidir (bkz. açık iş: "Eylül 2026 dosya eki arşivi").

---

## Be Ther Analizi — Orbit Yeni Özellik Önerileri (Notion `402165d9bca98176b6d8cc3ab68b4e25`, 23 Ekim 2026)

> Kaynak: Be Ther – Google Play · Analiz tarihi: 23 Ekim 2026. Durum: Ürün önerisi / Backlog adayı. Aşağıdaki fonksiyonlar Orbit'te geliştirilmiş olarak işaretlenmemiştir. Be Ther'ın doğrulanmış sosyal takvim yaklaşımından esinlenen Orbit'e özel önerilerdir.

### Amaç ve ürün fırsatı

Orbit'in mevcut grup, etkinlik, katılım ve sohbet yapısını kişisel planlama ile sosyal keşfi birleştiren bir ürüne dönüştürmek. Be Ther'dan alınacak temel fikir: kullanıcı yalnızca bir etkinliğe katılmaz; etkinlikle ilgilenir, kendi takviminde saklar, arkadaşlarının ortak ilgisini görür ve birlikte plan yapar.

### P0 — İlk geliştirilmesi önerilen yetenekler

1. **Kişisel etkinlik takvimi** — Aylık, haftalık ve liste görünümleri; kullanıcının ilgilendiği, katılacağı ve katıldığı etkinlikleri tek yerde toplama; farklı Orbit gruplarından gelen etkinlikleri tek takvimde gösterme; etkinlik detayına doğrudan erişim ve saat çakışmalarını işaretleme. Fayda: birden çok gruptaki sosyal planların takip edilmesini kolaylaştırır.
2. **Etkinlik ilgi ve katılım durumları** — İlgileniyorum (takip listesine ve takvime ekler; kontenjanı doldurmaz); Katılıyorum (gerçek katılım kaydı oluşturur; varsa kontenjan kurallarını uygular); Katılmayacağım (tercihi yansıtır). Durum değişikliklerinde ekran, katılımcı sayısı ve takvim tutarlı güncellenmeli.
3. **Arkadaşlık ve sosyal bağlantılar** — Arkadaşlık isteği, kabul/ret ve arkadaş listesi; arkadaş profili ve ortak grup bilgisi; gizlilik ve engelleme yönetimi.
4. **Ortak etkinlik ilgisi** — Etkinlik detayında, görünürlük izni veren arkadaşlardan kimlerin ilgilendiğini veya katıldığını gösterme (örnek: "3 arkadaşın bu etkinlikle ilgileniyor."). Kullanıcının sosyal etkinlik durumları varsayılan olarak gizlilik ayarlarına tabi olmalı.

### P1 — Deneyimi güçlendirecek yetenekler

5. **Sosyal takvim paylaşımı** — Özel, arkadaşlara açık veya seçili kişilerle paylaşım seçenekleri; varsayılan gizlilik: özel.
6. **Ortak müsaitlik ve etkinlik planlama** — Katılımcılar müsait gün/saatlerini seçer; organizasyon sorumlusu ortak uygun zamanlara göre etkinliği planlar; müsaitlik paylaşımı isteğe bağlı.
7. **Etkinlik hatırlatmaları** — Etkinlikten 1 gün, 2 saat veya kullanıcı tarafından seçilen süre önce bildirim; kullanıcı ve etkinlik bazında bildirim tercihleri.
8. **Takvim dışa aktarma ve senkronizasyonu** — İlk aşamada .ics dosyasıyla Apple Calendar, Google Calendar ve Outlook'a etkinlik ekleme; ileri aşamada uygun izinlerle çift yönlü senkronizasyon değerlendirmesi.
9. **Etkinlik önerileri** — Grup üyelikleri, ilgi alanları, geçmiş katılımlar ve izinli arkadaş ilgileri üzerinden öneriler; ilk sürümde kural tabanlı yaklaşım; yapay zekâ zorunlu değil.

### P2 — İleri aşama yetenekler

10. **Ortak arkadaş takvimi** — Paylaşım izni verilmiş arkadaşların etkinliklerini tek takvimde gösterme.
11. **Spontane etkinlik oluşturma** — "Bu akşam Kadıköy'de kahve içelim" gibi hızlı ve kısa ömürlü planlar oluşturma.
12. **Etkinlik sonrası anılar** — Katılımcı galerisi, fotoğraf paylaşımı ve geçmiş etkinlik arşivi.
13. **Sosyal etkinlik istatistikleri** — Katılım sayıları, ziyaret edilen gruplar ve birlikte katılım yapılan arkadaşlar; gizlilik ve ölçüm tercihleri korunmalı.

### Öncelik / etki / efor değerlendirmesi

Aşağıdaki 1–5 puanları tahmini ürün değerlendirmesidir, kullanıcı araştırması sonucu değildir.

| Yetenek | Öncelik | Etki | Efor |
| --- | --- | --- | --- |
| Kişisel takvim | P0 | 5 | 3 |
| İlgi / katılım durumları | P0 | 5 | 2 |
| Arkadaşlık sistemi | P0 | 5 | 4 |
| Ortak etkinlik ilgisi | P0 | 5 | 3 |
| Takvim paylaşımı | P1 | 4 | 3 |
| Ortak müsaitlik | P1 | 4 | 4 |
| Etkinlik hatırlatmaları | P1 | 4 | 2 |
| Takvim dışa aktarma | P1 | 3 | 2 |
| Etkinlik önerileri | P1 | 4 | 4 |
| Ortak arkadaş takvimi | P2 | 3 | 4 |
| Spontane etkinlikler | P2 | 4 | 3 |
| Etkinlik sonrası anılar | P2 | 3 | 3 |
| Sosyal istatistikler | P2 | 2 | 3 |

### Teknik mimariye olası etkiler

Mevcut kaynak notlarına göre Orbit: FastAPI + PostgreSQL + SQLAlchemy + Alembic backend; React + TypeScript + TanStack Query frontend. Önerilen veri modelleri: `friendships`, `event_interests`, `calendar_preferences`, `calendar_shares`, `event_reminders`, `availability_slots`.

Mimari ilkeler: İlgileniyorum ile Katılıyorum ayrı semantik ve ayrı kontenjan etkisi taşımalı; sosyal takvim ve arkadaş verileri yalnızca izinli kullanıcıya açılmalı, yetki kontrolü backend'de yapılmalı; join/leave sonrası cache invalidation ve optimistic update sorunları yeni özelliklerden önce ele alınmalı; API sözleşmesi netleştirilmeli; gerçek zamanlı sohbet ve çift yönlü takvim senkronizasyonu ayrı kapsam olarak değerlendirilmeli.

### Önerilen uygulama sırası

1. Event Interest: mevcut katılım işlemlerine "İlgileniyorum" durumunu ekle.
2. My Calendar: etkinlikleri aylık ve liste görünümünde sun.
3. Friendships: arkadaşlık ve gizlilik ilişkilerini oluştur.
4. Shared Interest: etkinliklerde ortak arkadaş ilgisini göster.
5. Calendar Sharing: izinli takvim paylaşımını ekle.
6. Reminders & Export: hatırlatma ve .ics dışa aktarmayı ekle.

### Hedef kullanıcı yolculuğu

Etkinliği keşfet → Takvimine ekle → Arkadaşlarınla ortak ilgiyi gör → Planla ve katıl → Deneyimini paylaş.

Not: Bu sayfa Be Ther'ın tüm işlevlerinin doğrulandığı bir fonksiyon envanteri değildir. Etkinlik keşfi, kişisel sosyal takvim, takvim paylaşımı ve ortak etkinlik ilgisi ilham kaynaklarıdır; geri kalan maddeler Orbit için tasarım önerileridir.
