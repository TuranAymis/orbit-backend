# Yayın akışı

Backend henüz yayında değil ve yayın hedefi tanımlı değil. Bu belge kontrolleri ve yayın kapısını anlatır; sunucu kurulumu issue #6, #7 ve #8'in konusudur.

## Kontroller
| Repo | Ne zaman | Ne çalışır |
| --- | --- | --- |
| `orbit-backend` (`ci.yml`) | PR ve `main`'e push | `python scripts/lint.py`; Postgres 16 ile `python -m pytest` |
| `orbit-web` (kendi `ci.yml` dosyası) | PR ve `main`'e push | `npm run build`, `npm run test`, tarayıcı E2E |

## Yayın kapısı (`deploy.yml`)
Yalnız GitHub'da Actions > Deploy > Run workflow ile elle başlar; push ya da merge yayın yapmaz. Yayını proje sahibi başlatır, ajan çalıştırmaz.

1. **Validate request:** `onay` boşsa (varsayılan) yalnız kontroller çalışır. `YAYINLA` dışındaki değer ya da `main` dışındaki dal koşuyu durdurur.
2. **Checks:** aynı commit üzerinde `ci.yml`'ın bütün işleri yeniden çalışır.
3. **Publish to production:** yalnız `YAYINLA` yazıldıysa ve bütün kontroller geçtiyse başlar. Biri kalırsa bu iş atlanır.

Bugün üçüncü adım bilerek hata verir: hedef yokken yapılmamış bir yayın başarılı görünmemelidir.

Kapının sınırları:
- Bu kapı yalnız `orbit-backend` içindir. Web yayını issue #9'da ele alınır; `orbit-web`'de yayın workflow'u yoktur.
- Barındırma servisi repoya doğrudan bağlanırsa (push'ta otomatik yayın) bu kapı atlanır. O özellik kapalı tutulmalıdır.
- `main` dalında zorunlu kontrol ayarı yoktur; kırmızı CI birleştirmeyi teknik olarak engellemez, yayını engeller.

## Hedef seçilince
`Publish` adımı gerçek komutla değiştirilir ve şu sırayı izler:
1. Veritabanı yedeği (`docs/backup-restore.md`).
2. Migration (`alembic upgrade head`); production'a uygulamak ayrıca onay ister.
3. `onay` verilen commit'in yayını; production ayarları `docs/security-checklist.md`'ye uyar.
4. `GET /health` yanıtının `{"status":"ok", ...}` olduğunun kontrolü.

Sır değerleri repoya yazılmaz; `production` ortamının gizli değerleri olarak girilir.

## Geri alma
Kapı yalnız `main`'den yayınlar. Bu yüzden hatalı değişiklik `git revert` içeren bir PR ile geri alınır ve `main` yeniden yayınlanır. Migration kendiliğinden geri alınmaz; şema geri dönecekse yedekten geri yüklenir (`docs/backup-restore.md`).
