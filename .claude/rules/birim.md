---
paths:
  - "src/app/03-*.js"
  - "src/app/04-*.js"
  - "src/app/05-*.js"
  - "src/app/07-*.js"
  - "src/app/08-*.js"
  - "src/app/09-*.js"
  - "src/app/10-*.js"
  - "src/app/11-*.js"
  - "src/app/15-*.js"
  - "src/app/26-*.js"
  - "src/app/29-*.js"
  - "src/app/31-*.js"
  - "src/app/36-*.js"
  - "src/app/39-*.js"
  - "tests/test_v53*.py"
---
# Birim: kg/cm ve lb/in (v53)

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- **Birim (v53, `src/app/26-birim.js`):** `settings.units` = `metric | imperial` (varsayılan `metric`; dilden bağımsız, Türkçe + lb ve İngilizce + kg mümkün; Profil `[data-units-opt]` "kg, cm" / "lb, ft, in", kurulum 2. adımda aynı seçici `obPickUnits`, `setUnits(u)` anında uygular). Göç adım 6 (`DATA_VER` 6): dataVer < 6 kayıt (sahip ve eski yedekler) `metric`; bozuk değer `normalizeState`'te `metric`. Yeni kurulumda `freshState`: `navigator.language` bölgesi `US` (`regionImperial`) → `imperial`. **Kayıt HER ZAMAN kg / cm**; yardımcılar yalnız gösterim/giriş: `isImperial`, `wUnit`/`lenUnit`, set kilosu `kgToDisp` (0,5 lb'ye yuvarlı) / `dispToKg` (kg 3 ondalık; 45/95/135/225/2,5 lb gidiş-dönüş birebir), vücut kilosu `bodyKgToDisp` (lb 1 ondalık) / `bodyDispToKg`, ölçü `cmToDisp` / `dispToCm`, boy `fmtHeight` / `ftInToCm` / `cmToFtIn` (Profil'de imperial'de iki kutu `#setHeightFt` / `#setHeightIn`), biçim `fmtW(kg, {body|fine})` / `fmtWNum` (metrikte `fmtKg(kg) + " kg"` ile birebir), çizim `wRaw` / `lenRaw`, metin `wTxt` (sözlük metnindeki "kg" → "lb", Türkçe ekleriyle: kg'a → lb'ye, kg'da → lb'de, kg'ı → lb'yi, kg'lık → lb'lik; kullanıcı metni wTxt'ten SONRA eklenir) ve `lenTxt` (cm → in); metrikte hepsi girdiyi/metni aynen döndürür (ekranlar piksel aynı). **Kayma yok kuralı:** gösterilen değer yeniden yazılırsa kayıttaki kg / cm DEĞİŞMEZ (`keepKg`, `keepBodyKg`, `keepCm`; boyda ft/in değişmediyse boy aynen); metrikte de Profil kilo/hedefi `round1` aynıysa saklı değer korunur. Plaka: `plateSet()` lb'de [45, 35, 25, 10, 5, 2,5], `barOptions()` 45 / 35 / 15 / 0 lb; `settings.barKg` kg saklanır, imperial'de hiçbir seçeneğe uymuyorsa (sahibin 20 kg = 44 lb) ayar yazılmadan **45 lb** varsayılır. Artış `wStep()` kg 2,5 ↔ lb 5; `incDisp`: kg kökenli adım en yakın 2,5 lb katına (en az 2,5). Hesaplar (Mifflin, protein g/kg, su kg × 35 ml) kg üzerinden; Hakkında metni değişmez; su açıklaması imperial'de "Kilona göre ({w} lb)". Besin g/ml ve su L birimden bağımsız. Test: `tests/test_v53_birim.py` (port 8811; bölüm 4: imperial modda bütün kontrol ekranları + kurulumda görünen metinde kg / cm yok).
