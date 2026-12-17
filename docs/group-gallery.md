# Grup galerisi

## Depolama ve dağıtım

Görseller `app/services/storage.py` içindeki `LocalDiskStorage` üzerinden, sunucuya özel `GALLERY_UPLOAD_DIR` dizinine yazılır. Varsayılan dizin `orbit-backend/uploads/gallery` olup git tarafından yok sayılır. Depolama anahtarı istemcinin dosya adından türetilmez; rastgele 32 haneli hex kimlik ve doğrulanmış içerik uzantısından oluşur. Servis yalnızca bu biçimdeki anahtarları okuyup silebilir. S3/R2 eklemek için aynı `save/path/delete` sınırında uzaktan nesne okuma arayüzü uygulanmalıdır. Çok sunuculu dağıtımda yerel disk yerine paylaşılan kalıcı depolama gerekir. `uploads/` dizini yedeklemeye dahil edilmelidir. Grup silinince galerideki dosyalar da silinir. Kayıt silindikten sonra dosya silinemezse istek başarılı sayılır, uyarı loglanır; artık dosyalar operasyonel olarak temizlenmelidir.

**Bağımlılık yok:** Yükleme multipart değil, ham istek gövdesidir; bu yüzden `python-multipart` gerekmez.

```bash
curl -X POST "http://127.0.0.1:8000/groups/<group_id>/gallery" \
  -H "Authorization: Bearer <token>" -H "Content-Type: image/png" --data-binary @foto.png
```

## Yetki

`GET /groups/{group_id}/gallery`, `GET /groups/{group_id}/gallery/{image_id}/file` ve `DELETE` etkin grup üyeliği ister; global `admin` bu okuma ve silme işlemlerinde istisnadır. `POST /groups/{group_id}/gallery` (yükleme) yalnızca etkin grup üyeleri için geçerlidir; global `admin` dahil üyelik olmayan hiç kimse yükleyemez. Abonelik seviyesi (`membership_level`) yükleme yetkisini değiştirmez. Diğer kullanıcılar 403, oturum açmamış kullanıcılar 401 alır. `PENDING` ve `BANNED` üyelikler etkin sayılmaz. Silme hakkı yükleyicide, grup sahibinde, grup üyeliğinde `OWNER` veya `ADMIN` rolü olanlarda ve gruba atanmış moderatörde (`GroupModerator`) vardır; bu işlemler etkin üyelik gerektirir. Platform rolü `moderator` (`UserRole.MODERATOR`) galeri silme yetkisi taşımaz; bu rolün galeride ne yapabileceği ürün kararı bekliyor. Liste yanıtındaki `can_delete` alanı web arayüzünü yönlendirir, son karar sunucuda verilir.

Gövde yalnız yetki kontrolü geçtikten sonra okunur ve 5 MiB ile sınırlıdır. `Content-Length` sınırı aşıyorsa istek hemen 413 alır; uzunluk bildirilmeyen (chunked) isteklerde gövde akarken sayılır. Hosting katmanındaki gövde limiti ayrıca yapılandırılmalıdır.

Görsel dosya rotası bearer token ve aynı üyelik kontrolünü uygular. Tarayıcı `<img>` isteğine token ekleyemediği için web uygulaması dosyayı yetkili `fetch` ile Blob olarak alıp geçici object URL kullanır. Yanıt `Cache-Control: private, no-store` döner. Genel statik dizin veya açık URL yoktur.

## Sınırlar ve hata kodları

Yalnızca JPEG, PNG ve WebP magic byte imzaları kabul edilir; istemcinin bildirdiği `Content-Type` güvenilir kabul edilmez. İmza kontrolü dosyanın tamamının geçerli bir görsel olduğunu kanıtlamaz; görseller yeniden kodlanmaz ve EXIF verisi (konum dahil) silinmez. Azami dosya boyutu 5 MiB (413). Desteklenmeyen içerik 415. Grup kapasitesi `GALLERY_MAX_IMAGES_PER_GROUP` (varsayılan 50) ve dolu galeri 409 döner. Kapasite kontrolünde grup satırı kilitlenir. Geçersiz yetki 401/403, bulunamayan grup/görsel/dosya 404 döner. Web tarafındaki tür ve boyut kontrolleri yalnızca erken geri bildirim içindir. Yükleme ve silme işlemleri çevrimdışı kuyruğa alınmaz.

Migration `c6d7e8f901ab`, `b5c6d7e8f901` head'ine bağlıdır. Yalnız izole test veritabanına uygulandı; production'a uygulamak kullanıcı kapısıdır. Testler: `ORBIT_TEST_DATABASE_URL=... python -m pytest app/tests/test_group_gallery.py app/tests/test_group_gallery_authz.py` (değişken yoksa API testleri atlanır).
