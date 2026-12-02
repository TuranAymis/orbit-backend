# Gözlemlenebilirlik: log, health ve uyarı

Kapsam: `[ORBIT] [06]`. Bu belge bağımlılıksız backend logunu ve health/uyarı yaklaşımını anlatır. Dış hata izleme (Sentry vb.), canlı uyarı kanalı ve frontend çalışma zamanı hata takibi bu belgede **tamamlanmış sayılmaz**; bunların kararı açık.

## 1. Backend operasyon logu (bağımlılıksız)

- Modül: `app/core/operational_log.py` (yalnız Python standart kütüphanesi ve zaten kurulu Starlette tipleri).
- Kayıt: `orbit.ops` logger'ı, stderr üzerinden, satır başına bir JSON nesnesi. `orbit.ops` kayıtları root logger'a yayılmaz (`propagate` kapalı). Uygulamanın diğer logları aynı stderr'e yazabilir; bu modül onları kontrol etmez.
- Uygulamaya bağlantı: `app/main.py` içinde `configure_operational_logging()` ve `OperationalLogMiddleware`.

### Olaylar ve alanlar

| Olay | Ne zaman | Alanlar |
|---|---|---|
| `http_request` | Yanıtlanan her HTTP isteği için tam olarak bir satır | `ts`, `level`, `logger`, `event`, `method`, `status_code`, `duration_ms` |
| `unhandled_error` (ERROR) | Yakalanmamış bir istisna yükseldiğinde; o istek için `http_request` yazılmaz | yukarıdakiler + `error_type` (yalnız sınıf adı; en fazla 80 karakter, `Error`, `Exception` veya `Warning` ile biten bir tanımlayıcı, değilse `Unknown`) |

Yanıt başladıktan sonra oluşan bir istisnada `status_code`, sunucunun kabul ettiği son durum kodudur; yanıt başlamadıysa 500.

Örnek satır (sentetik):

```json
{"ts":"2026-12-01T20:00:00.000+00:00","level":"INFO","logger":"orbit.ops","event":"http_request","method":"GET","status_code":200,"duration_ms":4.2}
```

### Yazılmayan veriler (kural)

Aşağıdakiler loga yazılmaz. Modül yalnız beyaz listedeki alanları yazar; bunların değerleri bu kapsamda üretilir (middleware), serbest metin alanı yoktur:
- istek yolu (path), sorgu dizesi (query), başlıklar, çerezler, istek ve yanıt gövdeleri;
- token, parola, e-posta, kullanıcı kimliği ve diğer kişisel veri;
- istisna metni ve yığın izi (yalnız istisna sınıf adı);
- serbest metin mesajı. Olay adları sabittir; bilinmeyen veya metin olmayan olay adı, ve INFO/ERROR dışındaki düzeyler `ValueError` ile reddedilir.
- `status_code` yalnız 100–599 aralığında yazılır; `duration_ms` sonlu bir sayı olmalıdır. Sayısal alanlara (`status_code`, `duration_ms`) doğrudan kişisel bir sayı verilirse modül bunu ayırt edemez. Bu nedenle kural, middleware ve `log_event` çağrılarının yalnız kendi ürettiği değerleri vermesine dayanır; kod incelemesinde kontrol edilmelidir.

Bu kural `app/tests/test_operational_log.py` ile sentetik değerler üzerinden test edilir.

### Bilinen sınırlar
- Yol ve kaynak kimliği yazılmadığı için belirli bir isteğin hangi kaynağa ait olduğu logdan okunamaz. Bu, bilinçli bir gizlilik tercihidir.
- `error_type` kuralı serbest metni engeller ama her tanımlayıcıyı engellemez: kod, sınıf adını bilerek vermek zorundadır. Bu, geliştiricinin kontrolündedir ve gözden geçirmede kontrol edilmelidir.
- Log dosyası veya akışı için dönüş (rotation) ve saklama süresi uygulama tarafında yoktur; stderr'in nereye yönlendirildiği hosting ortamına bağlıdır.
- Onaylı giriş noktaları yalnızca `log_event` ve `OperationalLogMiddleware`'dir. `orbit.ops` logger'ına doğrudan çağrı yapılmaz; formatter yine de değerleri temizler ama bu yol kabul edilmiş bir yol değildir.
- İstek iptal edilirse (`asyncio.CancelledError`, bir `BaseException`) o istek için satır yazılmaz; sayımda eksik kalır. Uygulama yanıt başlatmadan dönerse `http_request` satırı `status_code: 500` ile yazılır; istemcinin aldığı durum bundan farklı olabilir.
- `status_code`, ASGI `send` çağrısı tamamlandıktan sonra kaydedilir. Bu, istemcinin yanıtı aldığını garanti etmez; sunucu yanıtı tamponlamış olabilir.
- Logun saklanma süresi ve arama imkânı hosting sağlayıcısına bağlıdır. Render'da log erişimi ve saklama süresi **bu denetimde doğrulanmadı**.

## 2. Health

- `GET /health` → `{"status":"ok","app":"<APP_NAME>"}` (HTTP 200). Bu uç nokta mevcut ve testlidir (`test_security_hardening.py`).
- Render Blueprint `render.yaml` içinde `healthCheckPath: /health` olarak tanımlıdır.
- Dış sağlık izleyicisi (ör. harici zamanlanmış kontrol) **kurulmadı**. Bu bir hesap ve dış ağ gerektirir; kapı açık.

## 3. Uyarı yaklaşımı (dokümante, henüz canlı değil)

Şu an canlı uyarı yoktur. Önerilen, bağımlılıksız başlangıç:

1. `unhandled_error` satırları için eşik: 5 dakikada 3 ve üzeri → incelenmesi gereken durum.
2. Sunucu hatası oranı: 10 dakikalık pencerede `status_code >= 500` olan satırların (hem `http_request` hem `unhandled_error`) sayısı, toplam istek satırı sayısının yüzde 5'i ve üzeri → incelenmesi gereken durum.
3. `/health` 200 dönmüyorsa veya yanıt süresi uzun ise → yayın durumu kontrolü.

Bu eşikler **henüz bir uyarı kanalına bağlı değildir**. Kanal seçimi (e-posta, mesajlaşma, sağlayıcı paneli) ve hesap açılması kullanıcı kararıdır.

## 4. Açık kapılar (tamamlanmış sayılmaz)

| Kapı | Durum | Karar sahibi |
|---|---|---|
| Canlı uyarı kanalı | Açık; kanal ve hesap seçilmedi | Kullanıcı |
| Frontend çalışma zamanı hata takibi | Açık. Seçenekler: Sentry (yeni bağımlılık, hesap, DSN) veya bağımlılıksız ayrı bir uç nokta (yeni herkese açık yüzey). İkisi de kullanıcı onayı ister. | Kullanıcı (07.10'dan beri cevapsız) |
| Dış hata izleme (backend) | Açık; kararsız | Kullanıcı |
| Hosting log saklama ve uyarı özellikleri | Doğrulanmadı | Hosting kararı `[ORBIT] [12]` kartında |

## 5. Yerel doğrulama

- `app/tests/test_operational_log.py`: 14 birim testi (alan beyaz listesi, bilinmeyen olay ve düzey reddi, yöntem ve hata sınıfı doğrulaması, sabit logger adı, NaN/Infinity süresinin düşürülmesi, doğrudan logger çağrısının formatter'da temizlenmesi, idempotent yapılandırma, middleware'in yol/sorgu/istisna metni yazmaması, istisnada tek satır, `log_event`e bozuk sayısal değer verildiğinde çağıranı bozmaması). Veritabanı gerekmez.
- Tüm backend `pytest` çalıştırması DB'siz koşulur; DB'li testler atlanır (önceki denetimdeki beklenen davranış).
