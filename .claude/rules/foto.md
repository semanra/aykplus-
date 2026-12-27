---
paths:
  - "src/app/67-foto.js"
  - "src/app/68-en-foto.js"
  - "tests/test_v102_foto.py"
---

# Değişim fotoğrafları (v102 / 1.5)

- Yeri: İlerleme → Kilo, haftalık ortalamanın altı (`#ftCard`); tam ekranlar `#fotoPage`, alt pencereler `#fotoModal`. CSS öneki `ft-`.
- **Fotoğraf ve bilgileri `state`'e asla girmez:** ayrı IndexedDB `aykplus_foto` (depo `foto` = büyük resim + küçük, `liste` = yalnız küçük). Yedek dosyası, ayna, iCloud, paylaşım kartı, saat ve yapay zekâ metni fotoğrafı görmez. `state.settings`'te yalnız `photosShow` ve `photosHideTip` durur.
- Kayıt: `{ id, aci: on|yan|arka, gun, kg (her zaman kg veya null), ts, img, kucuk }`; resimler ArrayBuffer (Safari'de Blob saklama hatası var). Yazma iki depoda tek işlemdir; yarım kayıt kalmaz.
- Veritabanı yalnız Kilo ekranı açılınca okunur; "Tamamen gizle" açıkken hiç açılmaz (`ftStore` reddeder). Yedekten dönüş gizliliği kapatmaz.
- Her açılışta ve arka plana geçince bulanık başlar. Bu bir kilit değildir; metinlerde "kilitli / şifreli" deme. Uygulama değiştiricide web bulanıklığı yetişmez: `ftCurtain()` açık fotoğraf olduğunu `AykEntry.setPrivate`'a bildirir, perdeyi `SceneDelegate` çeker.
- `URL.createObjectURL` yalnız `ftMount` içinde; DOM parçası değişince geri verilir.
- Kilo: o günkü tartıdan hazır gelir, tartı geçmişini değiştirmez.
- **Geri al fotoğrafı kaybetmez:** silinen kayıt yalnız düğmede durur; `ftRestore` sekme değişse de, fotoğraflar gizlense de yazar, yazamazsa düğmeyi yeniden gösterir. Yalnız sıfırlama (`ft.wipes`) durdurur. Normal yazma `ftWrite`.
- Veritabanı yanıt vermezse `FT_WAIT` (10 sn) sonra hata döner; ekran kilitli kalmaz.
- Düğmeler sıra numarası değil `id` taşır (liste, Geri al ile kayar). Karşılaştırma aynı günün iki çekimini eşlemez; açı sırası Ön, Yan, Arka.
- Kaydetme ekranından çıkarken sorulur: kamerayla çekilen fotoğraf başka yerde durmayabilir.
- Fabrika ayarlarına sıfırla fotoğrafları da siler (`ftWipe`), onay metni bunu söyler.
- Test: `tests/test_v102_foto.py`.
