---
paths:
  - "src/app/64-*.js"
  - "src/app/65-*.js"
  - "src/app/66-*.js"
---
# Yapay zekâna sor (v101)

- **Ağ yok, sunucu yok.** Uygulama metin hazırlar; kullanıcı kopyalar ya da paylaş menüsüyle kendi yapay zekâ uygulamasına yollar (Yol A). Kestirmeler ve kendi sunucumuz (Yol B) kapalı karar.
- Soru = `yzQuestions(sekme)` satırı: `on` açık gelen veriler, `off` kapalı gelenler, `out` cevabın türü (`prog | meal | menu | rut`; yoksa cevap sohbette kalır). Veri = `YZ_DATA` satırı; `text` boşsa kayıt yoktur, satır kapalı durur. Kullanıcı gidecek metnin tamamını görebilir; `YZ_FMT` cevap biçimini tarif eder.
- Cevap güvenilmez metindir: yalnız `ad | miktar` satırları okunur, sayılar sınırlanır, ekrana `esc()` ile basılır. Başlık (`AYK+ PROGRAM / ÖĞÜN / MENÜ / RUTİN`) türü ve sekmeyi belirler.
- Ad kütüphaneyle birebir (`exKey` / `yzCore`) aynı değilse uygulama kendisi karar vermez; sarı kutuda sorar, hazır seçim yapmaz ve seçilmeden eklemez (`x.fresh`, `yzUnpicked`). Parantezdeki tür ("Single Leg") adda yoksa da sorar. Sık besin adları `YZ_FOODS` tablosundan (TR + EN) bulunur; "haşlanmış / ızgara" çiğ besine bağlanmaz. Gramı okunamayan miktar uydurulmaz ("Gram yaz").
- Örnek satırda `|` varsa `t()` değil `yzRaw()` kullan: `t()` ondan sonrasını çeviri bağlamı sayıp keser. Sohbetin yazdığı kalori hiç alınmaz.
- **Program:** aynı günde kalan hareketin kilosu, notu, dinlenmesi, kimliği korunur; yalnız set / hedef değişir. Şimdiki program `state.oldPrograms`'a (en çok 3) yazılır, Programım'ın sonundan geri gelir. Antrenman sürerken yerine konmaz. "Bugün bir yerim ağrıyor" cevabı yalnız sona eklenir.
- **Menü:** seçilen gün türünün menüsünün yerine geçer; eskisi `state.oldMenus`'te (tür başına 3) durur, Menülerim'den geri gelir. Bugün yenmiş (✓) ya da elle yazılmış öğün hiçbir yolda kaybolmaz (`yzKept`, `yzMenuSwap`). `allMealLists()` eski menüyü de kapsar. Kimlik önekleri: `meal_yz` menüde, `meal_yd` yalnız bugüne eklenen öğün, `meal_ym` "yalnız bugün" menüsü; `saveDayToMenu` buna bakar. Bugünün gün türü değiştirilmez.
- "Takılmış olabilir" = en iyi seti son 4 kayıtta artmamış ve son 45 günde yapılmış hareket (`yzStuck`). Teknik fotoğrafında çekim yönü harekete göre (`yzView`); AYK+ fotoğrafı almaz.
- Son soru `state.settings.yzQ`'da 1 gün durur (sohbetteyken uygulama kapanabilir). Soru bilinmiyorsa eşleşmeyen program "Sona ekle" seçili gelir.
- Test: `tests/test_v101_yz.py`, `tests/test_v101_yz_denetim.py`.
