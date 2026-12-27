---
paths:
  - "src/app/01-*.js"
  - "src/app/14-*.js"
  - "src/app/15-*.js"
  - "src/app/23-*.js"
  - "tests/test_v44*.py"
---
# Yeni kurulum ve örnek içerik (v44)

- **Yeni kurulum ve örnek içerik (v44):** `freshState()` (`01-temel.js`) genel varsayılanlar: kilo 70, boy 170, yaş 30, hedef kilo 70, `goal: "keep"`, `deficit: 0`, su 2,5, boş menü/takviye/tartı, tek boş gün "1. Gün", mobilite rutini yok; sahibin menüsü/programı/rutini uygulama kodunda YOK (yalnızca test fikstüründe). `loadState(allowFresh)`: yalnızca `storageImportFromLocal` (`!migratedAt`) veya `storageUseLegacy` (`!window.indexedDB`) çağırır; `ayk_plus_v5_idb = "1"` ise asla yeni kayıt açılmaz (veri kaybı riski). `settings.onboarded` false iken `syncOnboarding()` (`renderAll` sonu) `#onboard` açar (`src/app/15-kurulum.js`): 7 adım (karşılama, kişisel bilgi, hedef, hareketlilik, deneyim, örnek içerik üç kutu, özet + alt sınır satırı), girilenler `obDraft`'ta tutulur, `finishOnboarding()` hepsini TEK seferde yazar, yarıda kapanırsa baştan; "Yedeğim var" yedek geri yükler; açıkken `trainCtx()` true, `checkNewDay` arşiv yapmaz. Örnekler `src/app/14-ornek-icerik.js`: `buildSampleMenu(cal)` (hedef −%5…+%2, aşmaz), `samplePrograms("new"|"pro")`, `sampleMobility()`; boşsa Beslenme/Antrenman "İlk öğününü ekle" / "İlk hareketini ekle" kartları (`[data-empty-menu]`, `[data-empty-day]`). Profil → Hakkında `#pfAbout` (`renderAbout`): `HEALTH_NOTE`, gizlilik, hesap yöntemi ve kaynaklar, lisanslar.

- **Atla (v100):** İlk ekranda ve her adımda "Atla" var. `settings.setupSkipped` + `setupMiss` (örnek kalan bilgiler: cinsiyet, yaş, boy, kilo; hepsi varsa hedef) sonradan tamamlama kartını açar; Profil'den girilen bilgi listeden düşer (`setupFilled`). Hazır gelen kiloya dokunulmadıysa tartı yazılmaz (`obWSame`). Kullanıcının adını koyduğu boş gün silinmez. Geç kurulum `snapshot` + Geri al ile döner. Test: `tests/test_v100_atla.py`.
