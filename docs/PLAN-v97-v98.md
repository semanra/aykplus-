# Plan: v97 (App Store 1.0.2) ve v98 (App Store 1.1)

23 Aralık 2026. Kullanıcı fikirleri kabul etti (yapılış adımları, hatırlatmalar, program gönderme, widget, Apple Sağlık). App Store puan isteği ertelendi. Kademeli yayın yok, normal yayın. **Kullanıcı kararı (23 Aralık 2026): ayrı 1.0.2 yok; v97, v98 ve küçük işler tek güncellemede, App Store 1.1 olarak çıkar. v97 kodu bitti. Yayından sonra kod deposu gizlenir (ayrı onay), sonra yeni fikirler konuşulur.**

## v97 → 1.0.2 (yeni Apple yetkisi gerekmez)

### 1. Antrenman hareketlerinin yapılış adımları
- 187 ağırlık / karın hareketi (kütüphanedeki 199'dan 12 kardiyo hariç): 3–4 kısa adım + bir "Dikkat" notu, TR + EN.
- Mobilitedeki rehberin biçimi (`MOB_GUIDE`, `mobGuideHtml`) örnek alınır; hareketin adıyla eşleşir. Rehberi olmayan özel harekette bölüm görünmez.
- Yer: hareketin bilgi penceresi, hareketli görselin altı. Antrenman kartına yeni kalabalık eklenmez.
- Metinler kas grubu kas grubu yazılır; her grup ayrı bir gözle görselle ve hareket adıyla karşılaştırılır. Tıbbi iddia yok.
- Bitti: 187/187 TR + EN, eşleşmeyen ad yok, iki temada taşma yok.

### 2. Hatırlatmalar (iPhone uygulaması)
- Üç ayrı anahtar, hepsi varsayılan KAPALI: antrenman günü, tartılma, takviye. Her birinin günü ve saati seçilir.
- İzin yalnız ilk anahtar açılınca istenir. O gün iş zaten yapıldıysa bildirim gelmez.
- Dinlenme sayacının bildirimine (7001) dokunulmaz; ayrı kimlik aralığı. Yeni ayarlar `normalizeState` içinde varsayılanla.
- Bitti: gün / saat dilimi / yaz saati, izin reddi ve yeniden kurulum testleri geçer.

### 3. Programı arkadaşına gönderme
- Dosyada: gün adları, hareketler, set / tekrar, süperset, dinlenme. Dosyada YOK: kilolar, notlar, geçmiş, profil.
- Alan kişi önce önizleme görür, sonra gün olarak EKLER; kendi programı silinmez, Geri al vardır.
- Dosya dışarıdan gelen veri sayılır: boyut sınırı, biçim denetimi, `esc()`, bilinmeyen alanlar atılır.
- iPhone'da dosyaya dokununca AYK+ ile açılır (Info.plist dosya türü; Swift tarafı küçük).
- Bitti: bozuk / zararlı dosya testleri ve gönder → al → aynı program testi geçer.

## v98 → 1.1 (yeni Apple yetkisi gerekir)

### 4. Ana ekran widget'ı
- Küçük: kalan kalori + protein. Orta: aynı + sıradaki antrenman.
- App Group gerekir (uygulama ile widget'ın ortak alanı). Oraya yalnız gösterilecek birkaç sayı yazılır; asıl kayıt taşınmaz.
- Gece gün dönünce widget kendiliğinden yeni günü gösterir.

### 5. Apple Sağlık
- Yalnız OKUR: bugünkü aktif enerji. Kalori hedefini ve menüyü değiştirmez. Varsayılan kapalı.
- HealthKit yetkisi, izin metinleri (TR + EN), `privacy.html`, App Store gizlilik formu ve inceleme notu.

4 ve 5 aynı sürümde: ikisi de Apple hesabında yetki ve yeni imza profili ister, bu iş bir kez yapılır. Kilit ekranı / widget / Sağlık denemesi gerçek iPhone ister (Mac veya App Store sürümü).

## Ekip

| Rol | Ne zaman |
|---|---|
| Ana oturum | Kodu yazar, bulguları doğrular ve düzeltir |
| `veri-bekcisi` | 2 ve 3 bitince (yeni ayar, dışarıdan gelen program), 4'te paylaşılan alan |
| `ekran-denetcisi` | 1, 2, 3'ün ekranları bitince |
| `profesyonel-kullanici` | Her özellik bitince |
| `yayin-denetcisi` | GitHub'dan ve App Store'dan önce |
| Yeni: `spor-egitmeni` | 1'in metinleri: form doğru mu, görselle uyuşuyor mu, güvenli mi |
| Yeni: `iphone-denetcisi` | Bildirim, dosya açma, widget, Sağlık: Swift, yetkiler, Apple kuralları |

Denetçiler yalnız rapor verir. Her özellik: plan → test → kod → ilgili denetçiler → düzeltme → yerelde commit. Sürüm sonunda bütün testler, simülasyonlar, `yayin-denetcisi`.

## Ek (23 Aralık 2026): Liquid Glass menü, ada, iPhone özellikleri

Kullanıcı ada / kilit ekranı ve öteki iPhone özelliklerini kabul etti; Liquid Glass menünün yöntemi de kararlaştı. **Hâlâ "başla" bekleniyor.** Örnek görsel: Masaüstü, "AYK+ alt menü ve ada önerisi.png".

- **Alt menü (kullanıcı kararı):** iOS 26+ telefonlarda Apple'ın GERÇEK camı, kendi Swift eklentimizle (`UIGlassEffect`); hazır eklenti yok. Eski iPhone'larda ve web'de bugünkü menü AYNEN kalır; CSS ile cam taklidi yapılmaz. Kaydırınca küçülme yok.
- **Alt menünün yeri: 1.1.** Yerel menü web görünümünün üstünde durur; pencere, klavye, Profil ve kurulum açılınca gizlenmeli. Tek gezinme yolu olduğu için gerçek iPhone'da denenmeden yayınlanmaz; yerel menü açılamazsa bugünkü menü görünür.
- **Ekibe `temaci`:** koddan önce iki temada görsel örnek hazırlar (cam menü, ada, widget, hatırlatma ekranı), renk ve tasarım bütünlüğünü korur. `ekran-denetcisi` bitmiş işte hata arar; ikisi ayrı.
- **Simgeye basılı tutma, 1.0.2:** Antrenmanı başlat, Besin ekle, Su ekle.
- **Ada ve kilit ekranı, 1.1:** +15 sn / Dinlenmeyi atla; antrenman boyunca açık (sıradaki set, set sayısı, geçen süre; Apple sınırı 8 saat); Seti tamamla; Apple Watch / CarPlay küçük görünümü; iOS 27 yatay ada. Düğmeler iOS 17+.
- **Seti tamamla kuralı:** kilit ekranından gelen işlem sıraya yazılır, uygulama bir kez işler; çift kayıt ve kayıp olmaz. `veri-bekcisi` + `iphone-denetcisi` birlikte bakar.
- **Siri, Kısayollar, Denetim Merkezi, 1.1:** su ekle, antrenmanı başlat.

## 1.1 onaylanan tasarım (23 Aralık 2026)

Görseller: masaüstü `AYK+ 1.1 örnekler` (temacı, hepsinde öneri A).

- **Kilit ekranı kartı ve ada:** set sırasında "Set 2/4", hareket, kilo × tekrar, turkuaz "Seti tamamla". Dinlenirken süre, sıradaki set, geri al oku, "+15 sn", beyaz "Atla". Bütün setler bitince düğme yok, dokununca uygulama açılır. iOS 16'da düğmesiz aynı kart. Kart değişince ilk 3 saniyede "Seti tamamla" sayılmaz (Atla ve geri al'dan sonra 1 saniye: hemen basılan set kaybolmasın). İstek hangi set olduğunu taşır; aynı istek iki kez işlenmez. Geri al yalnız kilit ekranından basılan son seti alır; ok üç hâlde de görünür (kullanıcı, 23 Aralık akşam). Karta dokununca sıradaki set, bütün setler bittiyse kaydetme sorusu açılır.
- **Widget:** sayı önde; küçük = kalan kalori + protein, orta = aynısı + sıradaki antrenman. Aşımda "+180" ve "Aşım", hedef dolunca ✓. Gün dönünce boş gün hâli. Solu Beslenme'yi, sağı Antrenman'ı açar.
- **Cam menü:** renksiz cam, yalnız seçili simge ve ad bölüm renginde. iOS 26+; açılamazsa web menüsü görünür.
- **Apple Sağlık:** İlerleme → Genel, dört kutunun altında tek satır; anahtar Profil → Veri ve yedekleme'nin en üstünde, kapalı başlar. Sağlık verisi kayda (`state`), yedeğe ve iCloud'a YAZILMAZ.
