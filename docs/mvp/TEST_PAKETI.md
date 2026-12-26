# Orbit: MVP test paketi

Sürüm 1 · Denenen commit: DOLDUR (`orbit-backend`), DOLDUR (`orbit-web`) · Kontrol: kalite ajanı, DOLDUR (tarih)

İskelet. `DOLDUR` yazan yerleri ve sonuçları MVP kontrolünde `kalite` ajanı yazar.

## 1. Kısa özet
Orbit, yerel ve hobi topluluklarının gruplarını, etkinliklerini ve sohbetini bir araya getiren web uygulamasıdır. Üye bir grubu bulur, katılır, etkinliğe yazılır ve grupla konuşur. Kapsam bu yolculuğu baştan sona içerir. Ayrıntılı analiz: `docs/PRODUCT_ANALYSIS.md`. DOLDUR: kontrol sonucu.

## 2. MVP'de ne var, ne yok
**Var:** Kayıt, e-posta doğrulama, giriş ve çıkış; Gruplar: listeleme, katılma, ayrılma, yönetici ile oluşturma, grup galerisi; Etkinlikler: listeleme, katılma, ayrılma, yönetici ve atanmış moderatör ile oluşturma; Keşfet: grup ve etkinlik akışı, konumla ya da şehirle yakındaki etkinlikler; Grup sohbeti: gerçek zamanlı mesaj, yeniden bağlanma; Bildirimler: uygulama içi liste, tercihler, web push; Profil, rozetler ve bildirim ayarları; PWA: kurulabilir uygulama, kayıtlı grup ve etkinlik verisi, katılma ve ayrılma kuyruğu.
**Yok (sonraya kaldı):** Genel ayar formu (gizlilik, e-posta, tema, dil); Mobil uygulama ve mobil push; ödeme, ücretli üyelik ve satın alma ekranı; kullanıcı galerisi; kullanıcıların kendi grubunu açması; arkadaşlık, kişisel takvim ve ilgi durumu; harita; şikâyet ve engelleme.

## 3. Nasıl denersin
Yerelde: iki repo `docs/LOCAL_DEV.md` adımlarıyla açılır, adres `http://localhost:5173`. DOLDUR: denenen tarayıcılar, ilk açılış, sıfırlama.

## 4. Test verisi
Bütün veri uydurmadır. Hesaplar yalnız yerel ortamda çalışır; `python -m app.seed --default-users` oluşturur, parola hepsinde `123456`.

| Hesap | Rol | Kullanım |
|---|---|---|
| `free@orbit.local` | Kullanıcı | Orbit Builders üyesi ve sahibi; okunmamış bildirim |
| `paid@orbit.local` | Kullanıcı | Orbit Founders Circle üyesi ve sahibi |
| `moderator@orbit.local` | Moderatör | Yalnız Orbit Builders'a atanmış |
| `admin@orbit.local` | Yönetici | Grup oluşturma |

Örnek etkinlikler: Weekly Build Sync, Founder Office Hours (İstanbul koordinatlı). DOLDUR: ek veri setleri ve beklenen sonuçları.

## 5. Kabul kriterleri ve sonuçlar
V: verilen, Y: yapılınca, B: beklenen.

| Kod | Verilen / Yapılınca / Beklenen | Nasıl denendi | Sonuç | Kanıt |
|---|---|---|---|---|
| K1 | **V:** Yerel kurulum, e-posta konsol modunda, yeni bir adres **Y:** Kayıt formu doldurulur, konsoldaki doğrulama kodu girilir ve giriş yapılır **B:** Hesap doğrulanır, kullanıcı uygulamanın içine girer | DOLDUR | denenmedi | |
| K2 | **V:** Kayıt olmuş, doğrulanmamış hesap **Y:** Doğrulama ekranında yanlış kod girilir **B:** Hata mesajı görünür, hesap doğrulanmaz | DOLDUR | denenmedi | |
| K3 | **V:** Kayıt olmuş, doğrulanmamış hesap **Y:** Doğru parolayla giriş denenir **B:** Giriş reddedilir ve hesabın doğrulanması gerektiği yazılır | DOLDUR | denenmedi | |
| K4 | **V:** free@orbit.local ile giriş yapılmış **Y:** Çıkış yapılır, sonra korumalı bir adres elle açılır **B:** Giriş sayfası açılır, önceki kullanıcının verisi görünmez | DOLDUR | denenmedi | |
| K5 | **V:** Yeni bir adres **Y:** API'ye ücretli üyelik seviyesi taşıyan kayıt isteği gönderilir **B:** Ücretli hesap oluşmaz; oluşan hesap varsa ücretsiz seviyededir | DOLDUR | denenmedi | |
| K6 | **V:** free@orbit.local, üyesi olmadığı örnek grup **Y:** Gruba katılınır, sayfa yenilenir, gruptan ayrılınır **B:** Üye sayısı ve düğme her adımda doğru değişir, yenilemede korunur | DOLDUR | denenmedi | |
| K7 | **V:** free@orbit.local ile giriş yapılmış **Y:** Gruplar ve bir grubun detay sayfası açılır **B:** Grup ya da etkinlik oluşturma ve silme düğmesi görünmez; aynı istekler API'de 403 alır | DOLDUR | denenmedi | |
| K8 | **V:** admin@orbit.local ile giriş yapılmış **Y:** Yeni grup oluşturulur **B:** Grup listede ve detay sayfasında görünür | DOLDUR | denenmedi | |
| K9 | **V:** moderator@orbit.local, yalnız Orbit Builders grubuna atanmış **Y:** Orbit Builders'ta ve atanmadığı başka bir grupta etkinlik oluşturma denenir **B:** İlkinde etkinlik oluşur, ikincisinde istek reddedilir | DOLDUR | denenmedi | |
| K10 | **V:** Grubun etkin üyesi, 5 MB'tan küçük JPEG **Y:** Galeriye fotoğraf yüklenir, sonra silinir **B:** Fotoğraf galeride görünür, silince kaybolur | DOLDUR | denenmedi | |
| K11 | **V:** Grubun üyesi olmayan kullanıcı **Y:** Galeri sayfası ve görsel adresi açılmaya çalışılır **B:** Fotoğraf görünmez, API 403 döner | DOLDUR | denenmedi | |
| K12 | **V:** GPS bilgisi taşıyan JPEG, PNG ve WebP dosyaları **Y:** Her biri galeriye yüklenir ve geri indirilir **B:** İndirilen dosyalarda konum bilgisi yoktur, görseller açılır | DOLDUR | denenmedi | |
| K13 | **V:** Giriş yapmış kullanıcı, katılmadığı örnek etkinlik **Y:** Etkinliğe katılınır, sayfa yenilenir, etkinlikten ayrılınır **B:** Katılımcı sayısı ve düğme her adımda doğru değişir, yenilemede korunur | DOLDUR | denenmedi | |
| K14 | **V:** Tarayıcı konumu İstanbul (41.0082, 28.9784) olarak taklit edilmiş, izin verilmiş **Y:** Keşfet'te konum düğmesine basılır **B:** Founder Office Hours etkinliği kilometre bilgisiyle görünür | DOLDUR | denenmedi | |
| K15 | **V:** Tarayıcı konum izni reddedilmiş **Y:** Keşfet'te konum düğmesine basılır, şehir olarak Istanbul aranır **B:** Şehir araması çıkar, etkinlik listelenir, sayfa bozulmaz | DOLDUR | denenmedi | |
| K16 | **V:** Aynı gruba üye iki kullanıcı iki ayrı tarayıcıda sohbeti açmış **Y:** Biri mesaj gönderir **B:** Mesaj ötekinde sayfa yenilenmeden bir kez görünür | DOLDUR | denenmedi | |
| K17 | **V:** Sohbet açık, bağlantı kesilmiş, bu sırada başka üye mesaj yazmış **Y:** Bağlantı geri gelir **B:** Eksik mesaj görünür, hiçbir mesaj iki kez yazılmaz | DOLDUR | denenmedi | |
| K18 | **V:** Grubun üyesi olmayan kullanıcı **Y:** Grubun sohbeti API'den istenir **B:** 403 döner, mesaj görünmez | DOLDUR | denenmedi | |
| K19 | **V:** free@orbit.local, okunmamış hoş geldin bildirimi **Y:** Bildirim okundu yapılır ve sayfa yenilenir **B:** Bildirim okunmuş kalır, okunmamış sayısı azalır | DOLDUR | denenmedi | |
| K20 | **V:** Yerelde üretilmiş VAPID anahtarı; tarayıcı bildirim izni henüz sorulmamış (default); abonelik adresi testte yerel HTTPS sahte push ucuna çevrilmiş (sunucu HTTPS olmayan adresi 422 ile reddeder) **Y:** free@orbit.local Ayarlar'da bildirimleri açma düğmesine basıp izin verir, sonra moderator@orbit.local Orbit Builders grubunda etkinlik oluşturur **B:** Abonelik sunucuya kaydedilir ve izin verildikten sonra düğme kaybolur; sahte push ucuna şifreli istek ulaşır, service worker'a verilen push olayı "Etkinlik oluşturuldu" bildirimini gösterir | DOLDUR | denenmedi | |
| K21 | **V:** K20'deki abonelik; free@orbit.local Ayarlar'da etkinlik bildirimini kapatmış ve sayfayı yenilemiş **Y:** moderator@orbit.local, Orbit Builders grubunda yeni bir etkinlik oluşturur **B:** Tercih yenilemede kapalı kalmıştır ve push ucuna istek gelmez; tercih açılıp yeni etkinlik oluşturulunca yeniden gelir | DOLDUR | denenmedi | |
| K22 | **V:** Giriş yapmış kullanıcı **Y:** Profil adı değiştirilir ve sayfa yenilenir **B:** Yeni ad görünür | DOLDUR | denenmedi | |
| K23 | **V:** Hiç gruba katılmamış yeni hesap **Y:** Bir gruba katılınır ve profil açılır **B:** First group rozeti Earned olarak bir kez görünür | DOLDUR | denenmedi | |
| K24 | **V:** Gruplar sayfası bağlantı varken açılmış **Y:** Bağlantı kesilir ve gruplar sayfasına yeniden gidilir **B:** Kayıtlı liste ve verinin yaşını söyleyen uyarı görünür | DOLDUR | denenmedi | |
| K25 | **V:** Bağlantı kesik, üye olunmayan grup açık **Y:** Gruba katılınır, sonra bağlantı geri gelir **B:** İşlem kuyrukta görünür, bağlantı gelince bir kez gönderilir, yenilemede üyelik durur | DOLDUR | denenmedi | |
| K26 | **V:** Üretim derlemesi tarayıcıda bir kez açılmış **Y:** Ağ kapatılır ve sayfa yenilenir **B:** Uygulama kabuğu açılır, boş tarayıcı hatası görünmez | DOLDUR | denenmedi | |
| K27 | **V:** Giriş yapmış kullanıcı **Y:** Menü, Keşfet ve /membership adresi gezilir **B:** Fiyat, satın alma düğmesi, premium kartı ve üyelik seviyesi görünmez; /membership Keşfet'e yönlendirir | DOLDUR | denenmedi | |
| K28 | **V:** Telefon (390 px) ve masaüstü (1280 px) genişliği **Y:** Giriş, Keşfet, grup, etkinlik, sohbet, profil ve ayarlar gezilir **B:** Yatay kaydırma, üst üste binme ve konsol hatası yoktur | DOLDUR | denenmedi | |
| K29 | **V:** K28'deki yedi ekran **Y:** Otomatik erişilebilirlik taraması ve yalnız klavyeyle gezinme yapılır **B:** Kritik ya da ciddi bulgu yoktur, ana işlemler klavyeyle yapılır | DOLDUR | denenmedi | |
| K30 | **V:** İki reponun temiz kopyası, Docker açık **Y:** Yalnız docs/LOCAL_DEV.md adımları uygulanır **B:** Uygulama açılır, örnek hesapla giriş yapılır ve örnek gruplar görünür | DOLDUR | denenmedi | |
| K31 | **V:** free@orbit.local ile giriş yapılmış, ödeme kaydı yok **Y:** API'ye tamamlanmış durum taşıyan ödeme isteği, ardından üyelik yükseltme isteği gönderilir **B:** Tamamlanmış ödeme kaydı oluşmaz, yükseltme reddedilir ve hesap ücretsiz seviyede kalır | DOLDUR | denenmedi | |
| K32 | **V:** ANALYTICS_MODE=log ile çalışan backend **Y:** Yeni hesap kayıt olur, e-posta kodunu doğrular, giriş yapar ve bir gruba katılır **B:** Logda signup_completed, signup_verified, login_succeeded ve group_joined olayları bulunur; olaylarda kullanıcı ya da grup kimliği, ad ve e-posta yoktur | DOLDUR | denenmedi | |
| K33 | **V:** Yeni hesap ve örnek veriler **Y:** Giriş, Keşfet, gruplar, grup detayı, etkinlikler, etkinlik detayı, sohbet, profil ve ayarlar gezilir; görünen her isim, sayı ve zaman API yanıtıyla karşılaştırılır **B:** Koda yazılmış kişi, grup, mesaj, istatistik, takvim, etkinlik zamanı ya da güvenlik iddiası görünmez; işlevi olmayan arama kutusu ve sekme yoktur | DOLDUR | denenmedi | |
| K34 | **V:** free@orbit.local ile giriş yapılmış **Y:** Ayarlar sayfası açılır **B:** Bildirim tercihleri görünür; kaydedilemeyen profil, gizlilik, e-posta, tema ve dil alanları görünmez | DOLDUR | denenmedi | |
| K35 | **V:** Giriş yapmış kullanıcı, üyesi olmadığı örnek grup **Y:** Keşfet'teki grup listesinden gruba katılınır ve sayfa yenilenir **B:** Kart grubun gerçek adını ve Joined durumunu gösterir; üyelik yenilemede korunur, grup sohbet listesinde çıkar | DOLDUR | denenmedi | |
| K36 | **V:** Üretim derlemesi Chromium'da açılmış, uygulama kurulu değil **Y:** Uygulama manifesti ve kurulabilirlik denetlenir, kurulum istemi olayı verilince Ayarlar açılır **B:** Manifest ve simgeler hatasız yüklenir, service worker etkindir; Install app düğmesi görünür ve basılınca kurulum istemini açar | DOLDUR | denenmedi | |

## 6. Adım adım testler
DOLDUR: önce 15 dakikalık ana tur (K1, K6, K13, K14, K16, K10), sonra derin testler. Gerçek telefon ve gerçek push servisi "yalnız sen" diye işaretlenir.

## 7. Bilinen riskler ve açık hatalar
- Arayüzde bazı metinler Türkçe, gerisi İngilizce (#32).
- Şikâyet ve kullanıcı engelleme yok. Grup açmak yöneticide olduğu için risk sınırlı, ama halka açılıştan önce yeniden değerlendirilmeli.
- Sohbet mesajı yalnız uygulama içi bildirim üretir, web push göndermez. Web push bugün grup ve etkinlik oluşturulunca gider.
- Profile complete rozeti profil fotoğrafı ister, ama web'de fotoğraf alanı yok; bu rozet web'den kazanılamaz.
- Gerçek zamanlı sohbet tek sunucu süreciyle çalışır (`docs/realtime-chat.md`).
- DOLDUR: kontrolde bulunan düşük önemli hatalar.

## 8. Senin yerine verilen kararlar
Kaynak: `docs/DECISIONS.md`, "MVP kapsamı kararları". DOLDUR: kontrol sırasında eklenenler.

## 9. Senden gerekenler

| Ne | Neden | Maliyet | Ne zaman |
|---|---|---|---|
| Alan adı ve DNS kaydı | Web ve API için HTTPS adresi gerekir | Alan adına bağlı | "Canlıya al" dedikten sonra |
| E-posta gönderim (SMTP) hesabı | Gerçek kullanıcıya doğrulama kodu gitmesi için | Sağlayıcıya bağlı | "Canlıya al" dedikten sonra |
| Production gizli değerleri: veritabanı adresi, JWT anahtarı, CORS listesi, VAPID anahtarları | Gizli değer repoya girmez; değerler sunucuda verilir | Yok | "Canlıya al" dedikten sonra |
| GitHub'da production ortamı onayı ve main için zorunlu kontroller | Yayına ikinci onay ekler, kırmızı CI ile birleştirmeyi engeller | Yok | "Canlıya al" dedikten sonra |
| Gerçek telefonda web push ve ana ekrana ekleme denemesi | Otomatik test push servisini ve gerçek cihazı kapsamaz | Yok | "Canlıya al" dedikten sonra |
| Gizlilik metni ve kullanım koşullarının onayı | Gerçek kullanıcının e-postası, mesajı ve fotoğrafı saklanacak | Hukuki destek alınırsa ona bağlı | "Canlıya al" dedikten sonra |

## 10. Yayın planı ve geri alma
Hedef Turan'ın kendi sunucusu, Docker ile. Önce repo hazırlığı (üretim imajı, sunucu compose dosyası, yayın betiği; galeri dosyaları için kalıcı disk ve düzenli yedek), sonra veritabanı ve galeri dizini yedeği, bekleyen migration'lar, backend, web derlemesi ve duman testi. Kartlar "canlıya al" cevabından sonra açılır. Geri alma: Backend önceki imaja, web önceki derlemeye döner; migration geri alınamıyorsa yayından önceki veritabanı ve galeri yedeği birlikte yüklenir. DOLDUR: yayınlanacak commit'ler.
