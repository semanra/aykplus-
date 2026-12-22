---
paths:
  - "src/markup.html"
  - "src/tailwind.css"
  - "src/app/02-*.js"
  - "src/app/27-*.js"
  - "src/app/28-*.js"
  - "src/app/32-*.js"
  - "src/app/38-*.js"
  - "scripts/simge/**"
  - "scripts/gorsel/**"
  - "tests/test_v28*.py"
  - "tests/test_v31*.py"
  - "tests/test_v5[57]*.py"
  - "tests/test_v80*.py"
---
# Pencereler, renk değişkenleri, tema, animasyon, tasarım

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- **Pencereler (v33):** Ortak pencereler `openModal()` ile açılırken `trainCtx()` (Antrenman, Mobilite, İlerleme, Profil) doğruysa `.tm`, Beslenme'deyse (`nutriCtx()`) `.nm` sınıfı alır. Bu iki sınıf YALNIZCA pencere değişkenlerini verir (`--w-sheet/elev0/elev/elev2/line/text/text1/text2/muted/dim/faint/acc/focus/btn/btn-text/panel/p/k/over/warn-*`, köşe `--w-r-btn/--w-r-x`); ortak kurallar `:is(.tm, .nm)` ile tek kez yazılı. Pencere içi işaretleme bu değişkenleri kullanır: `bg-[var(--w-elev)]`, `text-[var(--w-muted)]`, dolu düğme `w-btn`. Eski `slate/emerald` sınıflarını yeni pencerelerde KULLANMA (v33'te çeviri katmanı kaldırıldı; istisna: plaka renkleri `PLATE_CLS` ve "aynı kiloda kal" sarı düğmesi). Pencere başlıkları ve bildirim metinleri kaynakta emojisiz yazılır (kullanıcının besin/hareket adlarındaki emojilere dokunulmaz). `exerciseModal` doğrudan Antrenman sınıflarıyla (`t-in`, `t-seg`, `t-field`).
- **Renk değişkenleri ve tema (v30–v31):** Antrenman ailesi (Antrenman, Mobilite, İlerleme, Profil, `.tm` pencereler, başlık, alt menü, sayaç hapı, `uiDialog`) renkleri YALNIZCA `--t-*` değişkenleriyle yazılır (`src/markup.html` başındaki `:root` bloğu): `--t-bg/surface/elev/elev2/elev0/sunk/well`, `--t-line/line2/line3/grid`, `--t-text/text1/text2/text3/muted/dim/faint/faint2`, vurgu `--t-acc` (dolgu), `--t-acc-text` (yazı/çizgi), `--t-on-acc`, `--t-acc-rgb` (saydam: `rgba(var(--t-acc-rgb), .15)`), `--t-panel*`, `--t-danger*`, `--t-warn*`, `--t-nav`, `--t-scrim`, `--t-knob-on`; grafik veri renkleri `--d-tq/gr/lv/wa/kg/over/dot` (+ `--d-on-*`). Bölümler yalnızca değişken değerini değiştirir: `body.theme-mob` (indigo + lavanta), `body.theme-prog` / `body.pf-page` (Grafit). JS'te sabit hex YAZMA: `bg-[var(--t-surface)]`, `text-[var(--t-text)]`; ters renk `bg-[var(--t-text)] text-[var(--t-bg)]`; SVG'de öz nitelik değil `style="fill:var(...)"`. Renkli dolgu üstündeki beyaz yazı (`text-white`) ve Beslenme özet kartı (`.n-hero`, her temada koyu) bilinçli istisna. Beslenme kendi `--n-*` değişkenleriyle.
  - **Görünüm (v31):** `state.settings.theme` = `system | dark | light` (varsayılan `system`; eski `nutriLight` alanı silinmez, kullanılmaz). `themeIsLight()`, `applyTheme()` (`html.light`, Beslenme'de `nutri-light`, `theme-color`, ayna `localStorage.ayk_theme`), `setTheme()`, `toggleTheme()` (= `toggleNutriLight`, başlıktaki `#nutriThemeBtn` her sekmede). Sistem değişimi: `matchMedia` olayı + uygulamaya dönüşte (`focus`/`visibilitychange`/`pageshow`) `onSystemTheme`. `<head>` içindeki küçük betik açılışta `ayk_theme`'i okuyup `html.light`, `theme-color` ve durum çubuğu meta'sını ayarlar (yanıp sönme yok; iOS durum çubuğu bir sonraki açılışta güncellenebilir). Profil → Ayarlar → Görünüm (`[data-theme-opt]`, anında uygulanır). Aydınlık değerler `html.light {…}`, `html.light body.theme-mob {…}`, `html.light body.theme-prog, html.light body.pf-page {…}`; vurgu yazı olarak koyulaşır (turkuaz `#0E7C72`, lavanta `#5B47C9`, Grafit `#18181B`). Vücut haritası aydınlıkta (v68) açık kartta 3D haritanın `light` temasıyla çizilir. Testler koyu sistemle açılır (`color_scheme="dark"`); `test_v31_tema.py` iki temada 18 ekranda okunurluk ölçer.
- **Üst başlık (v12):** Sol üstte logo yok; `#tabTitle` açık sekmenin adını yazar (`TAB_TITLES`, `applyTabVisibility()` içinde). Yanındaki `#brandTag` ("AYK+", v55'ten beri `ayk-yazi.svg` satır içi) yalnızca sayfa yüklenirken kısa Kinetic Slice animasyonuyla kaybolur; animasyon kapalıysa (`html.no-brand` / `animOK()` false) hiç gösterilmez. "Kaydedildi" yazısı kaldırıldı (kayıt hatası yine toast ile bildirilir).
- **Açılış, başlık ve animasyonlar (v55, `src/app/27-animasyon.js`):** Açılış ekranı "Portal Zoom" (simge + `scripts/simge/ayk-yazi.svg` satır içi gömülü), başlıktaki `#brandTag` "Kinetic Slice". Hepsi `animOK()` ile korunur: `settings.anim` (varsayılan açık, Profil → Animasyonlar anahtarı) VE sistem "hareketi azalt" kapalı VE `window.AYK_NO_ANIM` yok; testler ve `kontrol` aracı `AYK_NO_ANIM` ile açılır (animasyonlar son hâlinde, piksel karşılaştırması sabit). Her animasyon bloğu `/* v55 ANİM: … */` etiketlidir (kaldırmak için etikete göre ara); sayı sayma (`animNum`, kalan kcal işaret değiştirince saymaz), halka (`animRing`), set tiki, rekor parıltısı, dinlenme nabzı, sekme/pencere geçişleri. Tema geçişi View Transitions ile dokunulan düğmeden (başlık düğmesi veya Profil `setThemeOpt`) dairesel açılır; desteklenmiyorsa 300 ms çapraz solma (`theme-fade`). Simgeler `python scripts/simge/simge.py` ile `ayk-simge.svg`'den üretilir (`icon.png`, `icon-192.png`, `icon-512.png`; mağaza için `scripts/simge/icon-1024.png`). Veri/kayıt etkilenmez (yalnız `settings.anim`).
- **Profil fotoğrafı (v12):** Eski "uygulama içi logo" alanı `state.customIconDataUrl` artık profil fotoğrafıdır; sağ üstteki `#profileBtn` içinde (`#profileAvatar`) ve Profil'de (`#pfAvatar`) görünür, yoksa kişi simgesi. Yüklenen fotoğraf `shrinkPhoto()` ile 320×320 JPEG'e küçültülür (localStorage dolmasın diye). Paylaşım kartı her zaman `icon.png` kullanır. v37: v12 öncesi küçültülmeden kaydedilmiş fotoğraf (> `PHOTO_MAX_CHARS` 150 bin karakter) açılışta ve yedek geri yüklenince `slimOldPhoto()` ile küçültülür; açılamazsa dokunulmaz. İlk sürümlerin kaydı `ayk_plus_v4_state` yalnızca açılışta v5 kaydı vardı ve sorunsuz okunduysa (`hadV5State`) silinir.
- **Onay / metin girişi:** Antrenman, Profil ve (v21'den beri) Beslenme tarafında `prompt/confirm/alert` KULLANMA; temalı `uiAsk({title, message, input, ok, cancel, danger})` (Promise döner), `uiAlert()`, bağlama göre `askConfirm()` / `sayAlert()` / `askText()` kullan. Beslenmeden açılınca pencere `.nd` sınıfıyla beslenme temasında (koyu/gündüz) çizilir. v27'den beri Mobilite de temalı pencere kullanır (`trainCtx()` Mobilite sekmesini kapsar). Testlerde bu fonksiyonları `pg.evaluate` ile çağırırken `void fn()` yaz (Promise beklenirse test kilitlenir) ve `#uiDlgInput` / `#uiDlgOk` ile yanıtla.

## Bölüm temaları

**Antrenman bölümü teması (onaylandı, uygulandı):** saf siyah zemin `#000`; yüzey `#141416`; yükseltilmiş `#1E1E21`; çizgi `#2A2A2E`; metin beyaz / `#A1A1AA` / `#8B8B93`; **tek vurgu rengi logodaki turkuaz `#1FD1C1`** (üzerindeki yazı `#00201D`). Başlık ve sayılar `t-display` (AYKDisplay). Yardımcı CSS sınıfları `t-*` (bkz. `src/markup.html`). Esin kaynağı Lightweight! uygulaması; ama birebir kopya değil, kendi kimliği var.

**Vücut haritası (v68):** 3D görünümlü harita (Gemini Pro, kullanıcının aboneliğiyle üretildi; kaynak `tasarimlar/_paylasim/3d/kaynak-3d-gemini-tam.jpg`), `src/app/32-kas-harita.js` ile canvas'ta boyanır: koyu temada parlak turkuaz + ışıma, aydınlıkta açık gri figür + kontur ("Aydınlık 3"); parlaklık mutlak set sayısıyla (`muscleLevel`: tek antrenman 1→8+, hafta 1→20+). Paylaşım kartı, Antrenman "KAS YÜKÜ" ve bitiş özetinde. Küçük kaslar (`MINOR_MUSCLES`: Ön Kol, Boyun, İç Bacak, Kaval) listelerde yalnız çalışıldıysa ve yorumsuz.

**Beslenme bölümü teması (v13, "Emerald Obsidian", uygulandı):** zemin `#050706`; kart `#0E1210` (çizgi `#1A211D`); yükseltilmiş `#151B18`; metin beyaz / `#94A3B8` / `#7C8A9E`; **vurgu zümrüt yeşili `#22C55E`**, dolu düğme `#15803D` + beyaz yazı; özet kartı yeşil degrade (`.n-hero`). Makro renkleri: protein `#58B9F7`, karb `#E5B85B`, yağ `#E27C66`, su `#4EA8DE`, aşım `#FB7185`. Sınıflar `n-*` (bkz. `src/markup.html`). İlerleme v29'da "Grafit + kaynak renkleri" ile yeni temada (öneri B + A'dan Genel'deki 4 kutu ve tartı düğmesi; `tasarimlar/ilerleme-ozet.md`); Mobilite v27'de lavanta temaya geçti (`tasarimlar/mobilite-son.html`), v28'de zemini indigo-siyah. Tasarım denetimi: `docs/ANALIZ-tasarim.md`.

## Görsel ve simge dosyaları

- **Dosyalar:** `manifest.json`, `icon*.png` — Statik dosyalar (anatomy.jpg v68'den beri yüklenmiyor; kullanıcının eseri, repoda duruyor)
- **Dosyalar:** `src/markup.html` — HTML iskeleti + özel CSS + gömülü yazı tipi (AYKDisplay = Barlow Condensed 800 italik, OFL)
- **Dosyalar:** `img/kas-3d-etiket.png`, `img/kas-3d-isik.webp` — v68 3D kas haritası (etiket: palet gri indeks×17 = MUSCLES sırası + 2; ışık: gri). Üretim scripts/gorsel/kas_3d.py; boyama src/app/32-kas-harita.js
- **Dosyalar:** `img/olcu/` — v64 ölçü rehberi görselleri <anahtar>.webp (6 adet; üretim scripts/gorsel/olcu.py)
- **Dosyalar:** `img/hareket/` — v63 hareket görselleri <no>.webp (276 adet, şeffaf; eşleme src/app/30-gorsel.js; üretim scripts/gorsel/README.md)
- **Dosyalar:** `scripts/simge/` — v55 simge kaynağı: ayk-simge.svg (vektör), ayk-yazi.svg (açılış/başlık yazısı), simge.py (icon.png/-192/-512 + icon-1024.png üretir)
- (v63) Görseli olmayan harekette yer açılmaz; sw.js'te hareket görselleri ayrı kalıcı önbellekte.
- Tailwind sınıfları `build/pre.html` taranarak derlenir; rastgele değerler (`bg-[#141416]`, `text-[13px]`) kullanılabilir.
- Antrenman sekmesi seçiliyken `body.theme-train` sınıfı eklenir (siyah tema).
