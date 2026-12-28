# AYK+ — Proje Rehberi (Claude için)

Bu dosya her oturumda okunur; her işte geçerli kurallar buradadır. Güncel durum ve bekleyen işler: **`docs/DURUM.md`** (oturum başında oku). Konu ayrıntıları `.claude/rules/` içindedir (§6'daki tablo).

## 1. Proje nedir?

AYK+, Türkçe ve İngilizce bir fitness uygulamasıdır: **beslenme (makro takibi), antrenman (set/kilo kaydı), mobilite/esneme ve ilerleme**. Aralık 2026'dan beri **App Store'da yayında** ve gerçek kullanıcıları var.

- **iPhone uygulaması (asıl ürün):** Capacitor 8 paketi (`ios/`), depodaki derlenmiş `index.html`'i içinde taşır. Değişiklik kullanıcılara yalnız App Store'a yeni sürüm gönderilince ulaşır: GitHub → Codemagic derlemesi (elle başlatılır) → App Store Connect → Apple incelemesi.
- **Web sürümü (PWA):** `main`'e gönderilen değişiklik GitHub Pages ile 1–2 dakikada web sürümüne gelir; App Store kullanıcılarını etkilemez. `privacy.html` ve `support.html` mağaza sayfasının bağlantılarıdır, adresleri değişmemeli.
- **Veri:** Tamamen telefonda (IndexedDB `aykplus` + localStorage aynası; iPhone uygulamasında iCloud Drive yedeği). Sunucu, hesap, eşitleme yok. Kullanıcıların verisine uzaktan ulaşamayız: veriyi bozan bir hata geri alınamaz.
- **Yeni kurulum:** kayıt yoksa `freshState()` + `#onboard` kurulumu; dataVer ≤ 3 kaydı olan kurulumu hiçbir yolda görmez.
- **Kullanıcının cihazları:** iPhone ve iPad. **Mac yok.** iOS Safari davranışı her zaman öncelikli.

## 2. Dosya yapısı

```
index.html, foods.js, foods-en.js   ← üretilir, elle düzenlenmez (npm run build / scripts/usda/build_foods.py)
sw.js                ← Service worker (yalnız web sürümü; önbellek sürümü burada)
privacy.html, support.html   ← gizlilik ve destek sayfaları (TR + EN; elle düzenlenir)
src/markup.html      ← HTML iskeleti + özel CSS + gömülü yazı tipi
src/data.js          ← uygulamanın kendi besin listesi, hareket ve mobilite kütüphaneleri, varsayılan durum
src/app/NN-*.js      ← uygulama mantığı; ad sırasıyla birleştirilir (üst düzey const/let/setInterval sırası önemli)
                       00 depolama · 01 temel/durum · 02 arayüz · 03–04 beslenme · 05 hareket seçici · 06 mobilite
                       07 ilerleme · 08 profil/yedek · 09 kas/plaka/koç · 10 antrenman · 11–12 mutfak/besin veritabanı
                       13 renderAll + başlat · 14–15 örnek içerik/kurulum · 16–25 dil · 26 birim · 27+ adı içeriğini söyler
                       46 set girişi · 47 iki poz · 48 klavye · 49 besin arama kipi
                       42 yerel · 43 iCloud · 44 etiket okuma · 45 sayaç · 57 kilit ekranı · 58 widget · 59 Sağlık · 60 cam menü: yalnız iPhone (Swift karşılıkları ios/App/) · 61 antrenman çekirdeği (ekransız kurallar) · 62 Apple Watch'tan gelenler · 63 uygulamada ara (yeni özellik = `araFeats()` satırı) · 64–66 yapay zekâna sor · 67–68 değişim fotoğrafları · 69 bugün vaktim az · 70 iki salon · 71 ne yedin (cümleyle öğün) · 72 esneklik ölçümü · 73 v104 İngilizcesi
img/                 ← hareket görselleri, 3D kas haritası, ölçü rehberi, esneklik (üretim: scripts/gorsel/)
scripts/             ← build, native (www/), kontrol, usda, simge, gorsel, magaza, video, gizli_tara
tests/               ← Playwright (Python) testleri; tests/sim/ sanal kullanıcı simülasyonları
docs/                ← DURUM, SURUM-GECMISI, YOL-HARITASI-appstore, MAGAZA-asama6, planlar, analizler
```

Yeni kodu ilgili dosyaya ekle; yeni dosya gerekiyorsa numarayı sıraya göre ver. `t()` / `applyStaticI18n` üst düzey değerlendirme sırasında çalışmaz (açılış async, `EN` sonradan tanımlı).

## 3. Derleme ve test

```bash
npm install              # ilk seferde
npm run build            # src/* → index.html
npm test                 # bütün testler, Chromium, iPhone boyutu
npm run test:webkit      # aynı testler, iPhone'daki Safari motoru
npm run test:hepsi       # iki motor birlikte, aynı anda 5 paket (sürüm öncesi bunu kullan)
npm run kontrol -- --hizli   # son commit ile ekran karşılaştırması + okunurluk/44 px/taşma (-- --hizli yoksa hız da ölçülür)
npm run sim              # sanal kullanıcı simülasyonu; ayrıca sim:dokunma, sim:zaman
python tests/run_all.py v41_ v13_   # yalnız adı eşleşen testler (--webkit eklenebilir)
```

- Tailwind **CDN kullanılmaz**; sınıf adlarını JS içinde **tam ve sabit metin** olarak yaz (`"bg-" + renk` çalışmaz). Rastgele değerler (`text-[13px]`) kullanılabilir.
- Yeni test: `ortak_tohum`'dan `TEST_INIT`, açık `locale`, sabit bekleme yerine koşul bekleme. Ayrıntı `.claude/rules/test.md`.
- Veri yapısı veya `normalizeState` değişince `scripts/kontrol/bozuk_veri.py` ve `html_enjeksiyon.py`'yi de çalıştır; yeni ekran eklenince `scripts/kontrol/ortak.py` listesine ekle.

## 4. Sürüm çıkarma

Adımların tamamı **`/surum`** komutunda (`.claude/skills/surum/SKILL.md`). Özü: sürüm numarası `src/markup.html` (`AYK+ vN`) ve `sw.js` (`aykplus-vN`) içinde birlikte artar; sürüm kaydı ve `main`'e gönderme bütün testler geçmeden yapılmaz (ara kayıtta ilgili testler yeter); onay isteyen adımlar §8'dedir.

## 5. Kesin kurallar

- **Depolama anahtarı `ayk_plus_v5_state` asla değişmez.** Yeni alanlar `normalizeState()` içinde varsayılan değerle eklenir; eski kullanıcı verisi her zaman göç ettirilir, asla silinmez.
- **Kullanıcı verisi kutsaldır.** Veri yapısını değiştiren her işte eski formatla kaydedilmiş veriyle test yaz. Yeni biçim değişikliği = `migrateState()`'te yeni adım + `DATA_VER` + 1 + eski formatla test; `normalizeState` yalnız doğrular/temizler, değer uydurmaz. `dailyLogs` özetleri ve antrenman geçmişi hiç kırpılmaz.
- **Kullanıcı metni HTML'e eklenirken her zaman `esc()`**; `onclick` içine metin geçirirken `esc(JSON.stringify(metin))`.
- Kullanıcı/yedek verisinden gelen metni nesne anahtarı yaparken `Object.create(null)` veya `Map` kullan (v94).
- `exerciseHistory`, `dailyLogs`, `workoutLogs` içinde SON olmayan bir kaydı yerinde değiştiren kod `markPartDirty(parça)` çağırır (v85).
- **Sayılar:** Kullanıcı ondalık virgül yazar. Okurken `num()`, gösterirken `fmtNum()` (1 ondalık) veya `fmtKg()` (2 ondalık). Sayı girişleri `type="text" inputmode="decimal"`.
- **Birim:** Kayıt her zaman kg / cm; lb / in yalnız gösterim ve giriştir (`src/app/26-birim.js`). Değişmeyen değer yeniden yazılınca kayıt kaymaz.
- **Dil:** Arayüz metni `t("Türkçe metin")` / `tn(n, anahtar)` ile yazılır, İngilizcesi sözlüğe (`src/app/18`–`25`, `Object.assign(EN, {…})`) eklenir; eksik anahtar testte hata verir; `t()` dışında kalan Türkçe metin yalnız eski dosyalarda yakalanır (bkz. `dil.md`), yenilerde kendin bak. Statik HTML'de `data-t` / `data-t-aria` / `data-t-ph`. `src/app` içinde `t` adlı yerel değişken/parametre yasak. Veri katmanı (`exKey`, `normSearch`, kayıtlı anahtarlar) her dilde Türkçe. Metinler doğru Türkçe ("antrenman").
- **Dokunma alanı en az 44 px.** Kullanıcı bunu açıkça istedi.
- **Odak koruma:** `renderAll()` tetikleyen girişlere `data-fk="benzersiz-anahtar"` ver; yoksa iPhone'da klavye kapanır.
- **Silme işlemleri:** `snapshot()` → sil → `renderAll()` → `offerUndo("mesaj")`.
- **Onay / metin girişi:** `prompt/confirm/alert` kullanma; temalı `uiAsk()`, `uiAlert()`, `askConfirm()`, `sayAlert()`, `askText()` kullan.
- **Renk:** JS'te sabit hex yazma; `--t-*` (Antrenman ailesi), `--n-*` (Beslenme), `--w-*` (pencereler) değişkenlerini kullan. Yazı boyutu derlemede `--fs` ile ölçeklenir; JS'te satır içi `font-size` yazma.
- **İkonlar:** çizgi ikon (`svgI()`); başlık ve bildirimlerde emoji yok, kullanıcının besin/hareket/takviye adlarındaki emojiye dokunma.
- **Uygulama içi sayfa:** uygulamanın kendi .html sayfasına asla doğrudan gidilmez (geri dönüş yok); `openDocPage` ile pencerede göster (v93).
- **iPhone / web farkı:** dosya indirme/paylaşma, dış bağlantı, service worker `isNative()` ile dallanır. iCloud'a yalnız `icloudSync` yazar.
- **Gizlilik:** Yeni ağ isteği eklenirse `privacy.html` ve App Store gizlilik formu güncellenir.
- **Sınırlar (dürüstçe söyle):** web sürümünde titreşim, kapalıyken sayaç sesi/bildirim ve Apple Sağlık yok; iPhone uygulamasında dinlenme bildirimi, titreşim ve kilit ekranı sayacı var.

## 6. Mimari

- **Tek global durum:** `state` (bkz. `normalizeState`). Her değişiklikten sonra `renderAll()` çağrılır; o da yalnız açık sekmeyi (Beslenme'de yalnız açık alt ekranı) çizer ve `saveState()` yapar. Gizli bir ekranın DOM'una başka sekmeden güvenme.
- **Sekmeler:** `state.activeTab` = `nutrition | gym | mobility | progress`; Profil tam ekran `#profilePage`, alanlar kendiliğinden kaydedilir.
- **Öğünler:** `curMeals()` = menü (`state.meals` / `state.restMeals`), `dayMeals()` = bugünkü plan (`state.dayPlan`); saklanan `item.amount` değişmez, gösterim `effAmount`. Besin kimlikleri değişmez; kayda İngilizce besin adı yazılmaz.
- **Geçmiş:** `state.exerciseHistory[exKey(ad)]`, `state.workoutLogs`, `state.dailyLogs[YYYY-AA-GG]`.
- **Mobilite:** `state.mobilityRoutine.routines`; `mobilityLog` biçimi ve kayıtlı hareket adları değişmez.
- **Hedefler:** hepsi `getTargets()`'ten gelir.

**Konu dosyaları (`.claude/rules/`)** ilgili kodu Read/Edit ile açınca kendiliğinden yüklenir. Dosyayı kabuk komutuyla açtıysan veya işin birden çok konuya değiyorsa ilgili konu dosyasını önce kendin oku:

| Dosya | Konu |
|---|---|
| `depolama.md` | IndexedDB, ayna, iç yedek, bozuk kayıt, gün dönümü, veri sürümü adımları |
| `beslenme.md` · `hesap.md` | Beslenme ekranları ve besin veritabanı · kalori/protein hesabı, koç |
| `antrenman.md` · `mobilite.md` · `ilerleme.md` | İlgili sekmeler |
| `profil.md` · `kurulum.md` | Profil düzeni, otomatik kayıt · ilk açılış, örnek içerik |
| `arayuz-tema.md` | Pencereler, renk değişkenleri, aydınlık/koyu, animasyon, bölüm temaları |
| `dil.md` · `birim.md` | Çeviri kuralları · kg/lb, cm/in |
| `iphone.md` | Capacitor, Swift eklentileri, Codemagic, service worker |
| `saat.md` | Apple Watch: saatten gelen setler, kimlikler, "Saatten gelenler" kartı |
| `yapay-zeka.md` | Yapay zekâna sor: sorular, cevabın okunması, önceki program / menü |
| `foto.md` | Değişim fotoğrafları: ayrı veritabanı, gizleme, karşılaştırma |
| `test.md` | Test yazma kuralları, WebKit farkları, kontrol araçları, Windows'ta Python |

## 7. Tasarım

Antrenman saf siyah + turkuaz `#1FD1C1`; Beslenme "Emerald Obsidian" zümrüt `#22C55E`; Mobilite indigo-siyah + elektrik mor `#A364FF` (v99); İlerleme ve Profil "Grafit". Başlık ve sayılar `t-display`. Aydınlık tema her ekranda var. Renk ve bileşen ayrıntıları `.claude/rules/arayuz-tema.md`. Görsel değişiklikte ekran görüntüsüne iki temada bak.

## 8. Kullanıcıyla çalışma şekli

- **Türkçe** yaz. Kullanıcı teknik değil; adım adım, net anlat. Karar sorarken her seçeneğin sonucunu kısaca yaz.
- **Önce plan, sonra iş:** planı / önerileri sun, kullanıcı "yap" deyince başla. Onaylanan planın içindeki işler için yeniden sorma. Plan dışında gördüğün işi yapma, sonda listele.
- **Daha iyi bir yöntem varsa** kullanıcının söylediğinden, başlamadan önce söyle.
- **Sormadan yap:** okuma her zaman; onaylanan işin içinde düzenleme, test, yerel commit, `main` dışındaki dala gönderme (depo herkese açık: önce giden dosyalara bak), ücretsiz dakikalarla imzasız Codemagic derlemesi (`ios-derleme-kontrol`).
- **Her seferinde sor:** `main`'e gönderme (acil düzeltme dahil; günde en fazla 1–2 kez) · imzalı yükleme (`ios-testflight`), App Store'a gönderme, mağaza değişikliği · veri, dosya veya dal silme · canlı veriyi değiştirme · para, kredi veya ücretli kullanım · mesaj / e-posta gönderme · hesap ve gizli değer · kişisel veriyi dışarı gönderme · üçüncü parti araç, beceri veya eklenti indirme (önce kaynağını incele; ad, kaynak ve boyutu söyle) · plan dışı iş.
- **Düzeltmeler:** kullanıcı seni bir kez düzelttiğinde yalnız o işe uygula. Aynı şeyi ikinci kez söylerse kural yapmayı öner. İzin, para, silme ve yayın uyarıları ilk seferde kalıcıdır.
- Kullanıcı **hataya karşı çok hassas** ("hataya yer yok"). Bulduğun hataları açıkça söyle. İş bitince neyi denediğini, sonucunu ve neyi kontrol edemediğini yaz.
- **Test:** değişen yerin testi bir kez; bütün testler iş sonunda ve `main`'e göndermeden önce bir kez. Kayıt, depolama, veri taşıma ve güvenlikte gerektiği kadar.
- **Silme komutları:** `cd klasör && rm …` yerine her zaman tam yol ile sil; silmeden önce hedefe bak.
- **Gizli anahtar taraması:** `scripts/gizli_tara.py` her commit'ten önce kendiliğinden çalışır (yeni bilgisayarda bir kez `python scripts/gizli_tara.py --kur`). Durdurursa anahtarı çıkar; kancayı atlama (`--no-verify` yasak). API anahtarları koda / depoya yazılmaz.
- Başka yapay zekânın görüşünü doğrulamadan uygulama. Kullanıcının kararı üstündür; bu dosya eklenti becerilerinden üstündür.
- Aşama sonunda kod temizliği yap. Bu dosyayı kısa tut: ayrıntı konu dosyasına yazılır.
- Kullanıcının **istemediği** şeyler: sosyal ağ/akış (paylaşım görselleri istenir), vücut istatistik ekranı ("Body"), sıralama tablosu, hazır program şablonları (yeni kullanıcıya isteğe bağlı örnek program hariç), yakılan kaloriye göre değişen günlük kalori hedefi.

### Denetçiler (`.claude/agents/`)

Kodu ana oturum yazar; denetçiler yalnız rapor verir. Ne zaman çağrılacakları kendi tanımlarında yazar. Küçük işte kullanma; büyük veya riskli işte yazan ve inceleyen ayrı olsun. Farklı konulara bakanlar birlikte çalışabilir. Bulguyu düzeltmeden önce doğrula. Kullanıcı `temaci`'nin örneğini beğenmeden yeni ekran, pencere, widget, ada veya menü kodlanmaz; `profesyonel-kullanici` önerileri onaysız uygulanmaz.

## 9. Durum ve geçmiş

- Güncel durum, sıradaki ve reddedilen işler: `docs/DURUM.md`; her işin sonunda güncelle.
- Bütün sürüm geçmişi ve kararların gerekçeleri (v6'dan beri): `docs/SURUM-GECMISI.md`. Bir özelliğin neden öyle olduğunu ararken önce oraya bak; yeni sürüm notunu oraya ekle.
- App Store kararları ve aşamalar: `docs/YOL-HARITASI-appstore.md`.
