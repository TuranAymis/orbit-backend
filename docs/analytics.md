# Ürün analitiği

Kapsam: `[ORBIT] [07]`. Orbit'in gerçek kullanımını, kişileri izlemeden ölçen anonim olaylar. Dış servis, hesap, çerez ve veritabanı tablosu yoktur; istemciler (web, mobil) değişmez.

## Yaklaşım

- Olaylar sunucuda, işlem başarılı olduktan sonra `app/core/analytics.py` içindeki `track()` ile yazılır. Hedef bir adaptördür (`AnalyticsSink`); bugünkü adaptör stderr'e satır başına bir JSON yazar.
- `ANALYTICS_MODE=log` (varsayılan) olayları yazar, `off` kapatır.
- Analitik hatası isteği bozmaz: olay düşer, uygulama loguna yalnız hata sınıfının adı yazılır.

Yazılmayan veriler: kullanıcı, grup ve etkinlik kimliği (hash'i de), ad, e-posta, IP, cihaz bilgisi, aranan şehir ve kategori metni, koordinat, yarıçap. Bir özellik yalnız `true`/`false` ya da koddaki sabit değerlerden biri olabilir; şemaya uymayan olay yazılmaz. Zaman saate yuvarlanır.

```json
{"logger":"orbit.analytics","hour":"2026-12-25T15:00:00+00:00","event":"group_viewed","properties":{"is_member":false}}
```

## Olaylar

| Olay | Ne zaman | Özellikler |
|---|---|---|
| `signup_completed` | Hesap oluşturuldu (e-posta henüz doğrulanmadı) | – |
| `signup_verified` | E-posta kodu ilk kez doğrulandı, hesap açıldı | – |
| `login_succeeded` | Giriş başarılı | – |
| `group_viewed` | Grup ayrıntısı döndü | `is_member` |
| `group_joined` | Üye olmayan ya da bekleyen kullanıcı etkin üye oldu | – |
| `event_viewed` | Etkinlik ayrıntısı döndü | `authenticated` |
| `event_joined` | Kullanıcı etkinliğe katıldı | – |
| `discover_viewed` | `/discover` (`feed`) ya da `/discover/nearby` (`nearby`) sonuç döndürdü | `surface`, `has_category`, `has_city`, `has_date`, `has_results` |

Tekrar katılma isteği, başarısız giriş, hatalı kod ve bulunamayan kayıt olay üretmez.

## Funnel'lar

- **Kritik funnel, `activation`:** `signup_completed` → `signup_verified` → `group_joined` → `event_joined`
- `group_discovery`: `discover_viewed` → `group_viewed` → `group_joined`
- `event_discovery`: `discover_viewed` → `event_viewed` → `event_joined`

`login_succeeded` funnel adımı değildir; aynı kişi defalarca giriş yaptığı için oranı bozar.

## Sayıları alma

```bash
uvicorn app.main:app 2> app.log
python -m app.analytics_report app.log   # ya da log akışını standart girdiden ver
```

Çıktı olay sayılarını, keşif kullanımını (kaynak, filtre, sonuç) ve funnel adımlarını bir önceki adıma oranıyla JSON olarak verir. Dönemi verilen log dosyası belirler; analitik olmayan satırlar atlanır.

## Bilinen sınırlar

- Sayılar olay sayısıdır, tekil kişi sayısı değildir. Kimlik yazılmadığı için aynı kişinin adımları birbirine bağlanamaz; funnel oranı aynı dönemdeki toplamların oranıdır ve 1'i geçebilir.
- Etkinliğe katılmak grup üyeliği istemez; `activation` içindeki son iki adımın sırası zorunlu değildir.
- Sayfayı yenileme ve istemcinin tekrar isteği yeni görüntüleme sayılır.
- `POST /memberships/groups/{id}` (üyelik ekleme) ve grup kurucusunun kendiliğinden üyeliği `group_joined` üretmez.
- Olaylar uygulama loguyla aynı akıştadır. Sunucunun erişim logu IP ve yol yazıyorsa satır sırasından eşleştirme yapılabilir; canlıda analitik satırları ayrı saklanmalı ya da erişim logu kapatılmalıdır.
- Saklama süresi log ortamına bağlıdır; uygulama eski satırları silmez.

## Olay ekleme

`EVENT_SCHEMA`'ya adı ve izin verilen değerleri ekle, işlem başarılı olduktan sonra `track()` çağır, bu tabloyu ve `app/tests/test_analytics_api.py` dosyasını güncelle. Kimlik ya da serbest metin eklenmez.
