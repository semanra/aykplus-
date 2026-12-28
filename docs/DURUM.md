# AYK+ — Güncel durum

Son güncelleme: 28 Aralık 2026. Yalnız bugünü ve bekleyen işleri anlatır, her işin sonunda güncellenir. Biten iş buradan çıkar, `docs/SURUM-GECMISI.md`'ye yazılır.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0.1 (içinde v96) | 24 Aralık 2026 |
| Web sürümü (GitHub Pages, `main` = 72a3d38) | v104 | 28 Aralık 2026 |
| App Store 1.3 (derleme 10) | Yüklendi, incelemeye gönderilmedi | 28 Aralık 2026 |
| App Store 1.1 (v97 + v98, derleme 9) | **Reddedildi (24 Aralık, 2.5.1: Apple Sağlık arayüzde yeterince belirtilmiyor).** 28 Aralık'ta cevap yazıldı (hata düzeltmesi olarak geçmesi istendi, görünürlük sonraki sürümde sözü verildi); Apple'ın cevabı bekleniyor | — |

## Bekleyen işler (sırayla)

**Sıra (kullanıcı kararı, 28 Aralık):** (1) v103'ün son testleri ve kaydı → (2) gönderme: 1.1'in durumu, sonra yeni sürüm → (3) mağaza sayfası baştan → Apple onayından sonra depoyu gizleme → (4) **en son, bütün enerjiyle 3D figür** (temel artık kas modeli, `scripts/animasyon/kas/`). 23 ve 24 numara (kukla) yedek yol, şimdi kodlanmıyor.

**Tek sürüm (kullanıcı kararı, 28 Aralık):** Apple Watch (1.2) ile 1.3 ayrı ayrı değil, birlikte tek App Store sürümü olarak gider (dal `v100-esneme`). `docs/YAYIN-1.3-adimlar.md`'de birleşik adımlar ve metin taslakları var.
**Yayından önce eklenenler (v104, 28 Aralık):** öğünü tek cümleyle yazma · "bugün vaktim az" · iki salon · esneklik ölçümü · Apple Sağlık satırının görünür olması kodlandı. Dört denetimin bulguları düzeltildi, `test:hepsi` 228/228. Simülasyonlar ve imzasız derleme 17 temiz; saatin iki App ID'si ve profili hazır. `main` ve imzalı yükleme (`ios-testflight`, derleme 10) yapıldı. **Mağaza paketi hazır, kullanıcının beğenisi bekleniyor:** kampanya "Kaldır. Ye. Esne. +" (fikir Astra, uygulama Claude, müzik Gemini), masaüstünde `AYK+ 1.3 magaza paketi/ONIZLEME.html`; üretim `scripts/magaza/` → `cekim.py`, `vitrin.py`, `ses5.py`, `video5.py`, `paket.py`. İlk videoya (`video4.py`, `ses4.py`) kullanıcı 7/10 verdi: geçişler çok hızlı, biraz daha ciddi olsun, yemek uygulaması gibi duruyor ama tamamen spor da olmasın, bütün uygulama dengeli ve uyumlu tanıtılsın. **İkinci video hazır, notu bekleniyor:** kurgu Astra, yönetmen Claude; 28,8 sn, 100 BPM, müzik Gemini ("Iron Protocol", 105'ten 100 BPM'e yavaşlatıldı); pakette eskisiyle yan yana. **Kalan:** beğeni → App Store Connect'e girme → inceleme (ayrı onay). **İstenmedi:** Strong / Hevy geçmişini alma, sağ / sol ayrı set kaydı.

1. **1.1'in sonucu:** Apple cevabı kabul etmezse 1.1 bırakılır, düzeltme (Sağlık satırı) yeni sürümle gider; incelemeye yazılan notta satırın yeri anlatılır. O zamana kadar `main` temiz tutulur. Ret kod değil bilgi isteği de olabilir: 1.0, 7 Aralık'ta 2.1 ile reddedildi (cihazda ekran kaydı + 7 cevap istendi); kullanıcı kayıt göndermemeyi seçti, cevaplar yazıyla verildi. Yine istenirse kullanıcıya sor. Yayına girince aşağıdaki telefon listesi denenir.
2. **1.2: Apple Watch** (dal `v99-saat`). Plan ve kararlar `docs/PLAN-watch.md`, kod kuralları `.claude/rules/saat.md`.
   - 1–7. adımlar bitti (derleme 10: çekirdek testleri 41/41, bütün ekranların görüntüsü çekildi, değişenlere bakıldı).
   - 8. adım bitti (derleme 11: kadran kısayolu, çift dokunma, karttan geçiş derlendi, görüntülerine bakıldı).
   - **9. adım bitti (25 Aralık):** beş denetçi baktı; bulgular ve kullanıcının onayladığı beş kullanım önerisi kodlandı. Derleme 14 başarılı, `test:hepsi` 198/198 (derleme 13'te; sonra yalnız saatin Sağlık ekranı değişti). Yayın adımları ve metin taslakları: `docs/YAYIN-1.3-adimlar.md`. **Saat ekranları, "Yenilikler" metni ve genel plan onaylandı (25 Aralık).** Sürüm numarası v99 / 1.2 yapıldı. **Sürüm öncesi kontroller (25 Aralık, v99):** `test:hepsi` 198/198 (`v57_anim2` WebKit'te ikinci denemede), `sim` 100/100, `sim:zaman` sorunsuz, `sim:dokunma` 11/12 (10. kullanıcıda bir dokunuş zaman aşımı; tek başına tekrarda sorunsuz), `kontrol`: tek beklenmeyen fark aydınlık `g-paylas` (önizleme çizilmeden çekilmiş; 20 açılışın 20'sinde resim geldi). **Mağaza görüntüleri, güncellemeler bitince tamamen baştan yapılacak (kullanıcı kararı, 25 Aralık);** hazırdaki saat görüntüleri 1.2'ye geçici olarak konur (onaylandı). Sağlık açıklamasında tek "Devam" düğmesi var (kullanıcı kararı, 25 Aralık).
   - Yayın adımında (10, onayla): saat ve kadran için iki App ID + profil, App Group ikisinde, HealthKit yalnız saatte; 28 Aralık'ta yapıldı.
   - Gerçek saatte denenecek: titreşim, nabız, Sağlık kaydı, kadranın üç biçimi (tek renkli kadranda da), saat yeniden başlayınca kadran, antrenman telefonda bitince kadranın ne zaman değiştiği, çift dokunma (yalnız set ekranında), karttan saatte açılma.
   - Kararlar: tasarım A "Sayı önde", animasyonlu · esneme ekranları ve özetteki "Esneme · 8 dk" düğmesi 1.3'te, elektrik mor · öndeki hareket yarımken son hareket bitince dinlenme başlar · deneme yayından sonra sahibinin saatinde (watchOS 27.2.1).
   - 1.2 ile ayrıca: küçük animasyonlar, 90/90 Hip Switch görseli (190), Mobilite'de elektrik mor, telefondaki dört eski hatanın düzeltmesi.
   - **1.3 = v100 + v101 + v102 (dal `v100-esneme`, 27 Aralık):** saatte rehberli esneme, kurulumda "Atla", etiket okuma, uygulamada arama, **Yapay zekâna sor (1.4)**, **değişim fotoğrafları (1.5)** ve 55 maddelik cila kodlandı; ayrıntı `docs/SURUM-GECMISI.md`. Üçünün tek App Store sürümü (1.3) olması önerildi, sürüm numarası dalda 1.3 / v102; **kullanıcı onayladı (28 Aralık), saat de içinde.** Kodda "1.4 / 1.5" geçen yerler bu planın adım adlarıdır.
   - 1.3 gerçek saatte denenecek: bilek aşağıdayken taraf ve son titreşim · antrenmanı kaydedip hemen "Esneme" · esnerken başka uygulamada antrenman başlatmak · Digital Crown ile çıkıp dönmek · 1 saatlik sınır · VoiceOver ile tam seans.
3. **Kodu gizleme (kullanıcı kararı, 28 Aralık: mağazaya gönderilip Apple onayladıktan sonra; web sürümünü kullanan yok, gerek kalmadı):** 1.1 birkaç gün sorunsuz çalışınca, onayla. Depo gizli olur; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` durur, adresler aynı kalır. Yeni depoya `index.html` konmaz: telefondaki eski web uygulaması onu açar ve verilere ulaşılamaz. Adımlar `docs/YOL-HARITASI-appstore.md`. Sahibin web verisi yedekli.
4. **Onayla silinebilir:** `v98-derleme` dalı; Codemagic'teki geçersiz `ayk_appstore` ve `ayk_sayac` profilleri (geçerli olanlar `ayk_appstore_v98`, `ayk_sayac_v98`).
5. **Abonelik (Pro):** plandan çıktı, fikir olarak duruyor; kullanıcı sayısı çok artarsa (kullanıcı kararı, 25 Aralık). Web sürümünün geleceği o zaman konuşulur.

6. **Yapay zekâna sor ve değişim fotoğrafları: kodlandı** (kararlar aşağıda). Sunucu ve hesap yok: soru ve kullanıcının seçtiği veri, telefonundaki kendi yapay zekâ uygulamasına (ChatGPT, Claude, Gemini) gider; cevap yapıştırılır, önizlenir, onayla eklenir. Antrenman, beslenme, ilerleme ve mobilitede olacak. Örnekler masaüstünde `AYK+ Yapay zekâ örnekleri`; yeni sekmelerin örneği beğenilmeden kod yok.
   - Kararlar (25 Aralık): 4, 5, 6 numaralı örnekler beğenildi. Gelen programda önizlemede seçilir, **"Eski günlerin yerine koy" hazır işaretli**; değiştirmeden önce eski programın kopyası saklanır ("Geri al" yalnız bir sonraki değişikliğe kadar yaşıyor). Besinde yapay zekânın kalorisi alınmaz, yalnız ad ve gram.
   - Tam bağlantı (Yol B: sunucu, hesap, KVKK) fikir olarak duruyor; sunucu gideri düşük (tahmini 100.000 kullanıcıda ayda 90–250 $), asıl yük güvenlik ve hukuk.
   - **1.5: vücut değişimi fotoğrafları (kullanıcı onayladı, 25 Aralık; önceki "istemiyorum" kararı kalktı).** İsteyen kullanır; fotoğraf yalnız telefonda durur, aynı açıdan çekilenler yan yana görünür. Depolama ve yedek planı koddan önce.
   - **Etiket okuma (27 Aralık):** görünür düğme eklenmeyecek, "Özel besin" içinde kalır; uygulama içi aramayla bulunur (kullanıcı kararı). Doğruluk v100'de düzeltildi: eğik fotoğraf, binlik nokta, tutarlılık uyarısı; 32 örnek etiketin hepsi doğru (etiketleri biz yazdık, gerçek kamera telefonda denenecek).
   - **Hareket videosu denemesi (25 Aralık, Google Flow, Omni 1.2 Flash, ilk + son kare, 3 sn = 9 kredi):** 4 hareketten 3'ü temiz (deadlift, swing, 90/90 Hip Switch); Bulgarian'da çift görüntü var, nedeni iki karede sehpanın 40 px kayması. Kareler üretimden önce hizalanmalı (`bulgarian-2h.png` hazır). Küçük hâli (480 px, ~5 sn döngü) 0,10–0,14 MB. Videolar `build/video-deneme/` ve masaüstünde `AYK+ Hareket videoları (deneme)`. Bütün hareketler için karar verilmedi. **İkinci yol (kullanıcının fikri):** yalnız figürün ön / yan / arka görünüşü verilince (`figur-*.jpg`, "İçerik öğeleri") görüntü belirgin daha iyi, ama 90/90'ın ikinci yarısı yanlış (tek bacak iniyor). Sıradaki öneri: bu videodan doğru başlangıç karesini alıp aynalayarak ilk + son kare vermek (`yeni-1.png`, `yeni-2.png` hazır); onay bekliyor. Üçüncü yol: Blender 5.3 kurulu, durdurulan 3D figürün iskeleti hazır (`AYK-animasyon-deneme/3d-figur/ayk.blend`).
   - **Blender yeniden (26 Aralık, kullanıcı istedi):** durdurulan 3D figür Opus 5.6 ile baştan ele alındı. Kötü bükülmenin nedeni derinin kemiğe doğrudan bağlı olmasıydı; yerine hacim koruyan et hesabı yazıldı. Squat (iki açı) ve 90/90 Hip Switch çizildi, kredi harcanmadı. Yöntem ve adımlar: `scripts/animasyon/opus/BENIOKU.md`; veriler masaüstünde `AYK-animasyon-deneme/opus`. Flow'da ilk + son kareli 90/90 da düzgün çıktı (`6 90-90 yeni figür, düzeltilmiş.mp4`, 9 kredi). Uygulamaya konması ve hangi yolla sürüleceği kullanıcının kararını bekliyor.
   - **Figür 2. tur (26 Aralık):** kullanıcı ilk hâle 3,5/10 verdi (kalça doğal değil, kas rengi istediği gibi değil; hedef = uygulamadaki hareket resimleri). **Figür beğenilmeden yeni harekete geçilmez.** Kalça ve diz eklemi düzeltildi, kaslar yeniden çizildi, renk ve ışık halkası eklendi. Kör puanlar: görsel 4,8 → 6,4, antrenman 6 → 7. Kalan: omuz, diz kapağı, eller, ayak parmakları; mobilite için kas tablosu.
   - **Figür 3. tur (26 Aralık gecesi, kullanıcı uyurken; hedefi 9/10, önceki notu 5/10):** deri uygulama resimlerinin mürekkep tarzında yeniden boyandı (Gemini Neon, üyelik içinde), eller, ayaklar, diz, boyun, yüz ve duruş düzeltildi, parlama yanıp sönüyor. Kör denetçi 6,5 → 8 (uygulama resmi 8,5), Astra 6.3 7,2–7,4. 9'a ulaşılmadı. **Kullanıcının notu bekleniyor; beğenmeden yeni harekete geçilmez.** Beğenirse sıradaki: barbell squat, sonra kol ve gövde kaslarının parlama haritası. Masaüstünde 12–14 squat, 15–16 90/90 videoları. Yöntem: `scripts/animasyon/opus/BENIOKU.md`.
   - **Figür 4. tur (27 Aralık gecesi, kullanıcı uyurken; 3. tura notu 6,9, hedefi 9+):** kalça yuvarlatıldı, el ve ayak insan ölçüsüne getirildi, lifler inceltildi, renk ve hale sakinleştirildi, ayak üstüne kiriş ve tırnak eklendi, zemine temas gölgesi geldi, 90/90 yeni duruş ve tam döngüyle yeniden yapıldı. Son puanlar (squat / 90/90; yanında uygulama resmi): Astra 7,3 / 6,8 (9,0), resimsiz 6,7 / 5,9; bağımsız değerlendirici 7,6 / 6,7 (7,8). **9'a ulaşılmadı.** Kalan: 90/90'ın ön kamerasında öndeki bacak düz ve uyluk kısa görünüyor (ölçü: diz hep 89–105° bükülü, sorun kamera açısı), el ve ayaklar bacağa göre düz, mor geçişin kenarı pürüzlü, boyun kalınca. **Kullanıcının notu bekleniyor; beğenmeden yeni harekete geçilmez.** Masaüstünde 17–19 squat, 20–21 90/90 ve `Figür, 4. tur, önce ve şimdi.png`; çalışma yedeği `AYK-animasyon-deneme/opus/tur4`. Fikir: figür beğenilirse uygulama resimleri de büyük cilada aynı figürden üretilebilir (karar kullanıcının).
   - **Kullanıcının kararı (27 Aralık):** 4. tur kötüleşmiş, 3D'de 16 numara (3. tur) daha iyi; en beğendiği ise 6 numara (Flow videosu). 3D'nin eksiği: kaslar oyulmuş değil boyanmış, kas hareketi yok. 6'nın üstüne kredisiz mor kas parlaması eklendi (`22 90-90, 6 numara + mor kas parlaması.mp4`, yöntem `scripts/animasyon/flow/BENIOKU.md`); **notu bekleniyor**. Beğenirse ana yol Flow + bu parlama; her Flow üretimi yine onayla. 3D için iki seçenek açık, karar kullanıcının: Astra'nın önerdiği 2 saatlik karın kabartması denemesi (boyasız), ya da kasları oyulmuş hazır model (ücretli, lisansı doğrulanmadı).
   - **Figür ertelendi (kullanıcı kararı, 27 Aralık):** önce uygulama. Devam edilirse temel 3. tur.
   - **Gece araştırması (28 Aralık, kullanıcı istedi; yalnız araştırma ve örnek, uygulamaya bir şey girmedi):**
     - **Yeni yol, "kukla":** uygulamadaki iki pozlu çizim kodla bükülüp hareket ettiriliyor; tarz birebir korunuyor, kredi harcanmıyor. Goblet squat ve lateral raise örnekleri masaüstünde (23 ve 24 numara), yöntem `scripts/animasyon/kukla/BENIOKU.md`. Gövdenin döndüğü hareketlere (90/90) uymaz. **Kullanıcı: "hiç fena olmamış, kullanılabilir" (28 Aralık).** Öneri: uygulamaya video koymadan, var olan resmi telefonda aynı ağla bükmek (dosya küçük kalır, iki temada saydam). **Kullanıcı kararı: yedekte kalsın, odak 3D figür.**
     - **Flow daha ucuz olabilir:** 360p'de 3 sn = 3 kredi, 1080p'ye büyütme ücretsiz görünüyor (denenmedi, ince çizgiler bozulabilir). Dönen hareketler için aday. Deneme onay ister.
     - **Yeni 3D figür (kullanıcı indirmeye izin verdi):** `human-muscle-rig` (CC BY 4.0, künye şart) uygulama resimlerinin tarzında çizdirildi; kaslar gerçekten ayrı. Yöntem `scripts/animasyon/kas/BENIOKU.md`, örnek masaüstünde 25 numara. **Kullanıcının notu bekleniyor.**
     - **Uygulama fikirleri:** seçildi, yukarıda. Önerilmeyenler: fotoğraftan kalori, hazır olma puanı, kamerayla tekrar sayma.
   - **Kestirmeler: kapandı (26 Aralık, kullanıcı kararı).** 1.4 yalnız kopyala-yapıştırla yapılacak. Neden: iPhone 13 Pro'da (iOS 27.2.1) "Ask ChatGPT" eyleminin mesaj alanı yok ve cevabı geri vermiyor; "Use Model" çıkmıyor. "Ask Claude" denenmedi.
7. **Büyük cila (kullanıcı kararı, 25 Aralık):** bütün geliştirmeler bitince, çok sayıda ajanla (ultracode) eksikler, animasyonlar, pratiklik ve yaratıcı öneriler taranır. Önce liste ve örnekler, kullanıcı seçince kod.
   - **Hata taraması bitti (27 Aralık):** 55+ küçük düzeltme v102'de. Derleme 16 başarılı (saat çekirdeği, iPhone, 230 saat görüntüsü). `test:hepsi` (iki motor), `kontrol`, 100 kullanıcı simülasyonu geçti. Derleme 16'dan sonra yalnız saatin özet düğmesi değişti (40 mm İngilizcede "Stretch 8 min"), derlenmedi: sonraki Swift işiyle birlikte. Codemagic Aralık: 180 / 250 dk kullanıldı (bir kontrol derlemesi artık ~26 dk); 1.2 yayını için dakika ayır.
   - **Görsel cila kodlandı (28 Aralık, v103):** kullanıcı 5 önerinin 4'ünü ve küçük düzen önerilerini seçti; su ve takviye öğünlerin üstünde kalıyor. Hareket, dokunma ve görünüm maddeleri `docs/SURUM-GECMISI.md`'de.
   - **Üç küçük ek kodlandı (kullanıcı onayı, 28 Aralık):** esnemede daireye dokununca duraklatma · Geçmiş'te küçük "+" · açık sekmeye yeniden dokununca başa dönme.
8. **Mağaza sayfası baştan:** ciladan sonra, bütün görüntüler (iPhone + saat).

Ertelenen: App Store puan isteği. TestFlight Apple tarafındaki hata yüzünden kullanılmıyor. Mac'i sahibi eline geçince söyleyecek (sorma).

## Telefonda denenecek

**1.1 telefonda denenecek:**
- Simge kısayolları uygulama kapalıyken ve arka plandayken (su bir kez eklenmeli), iPad'de de. `.aykprogram` dosyası WhatsApp, Mail, AirDrop ve Dosyalar'dan; "Program ekle"de dosya seçilebiliyor mu.
- Hatırlatmalar: uygulama kapalıyken dokununca doğru ekran · son takviyeyi işaretleyip hemen kilitleyince o günkü bildirim gelmemeli · dinlenme sayacıyla birlikte · uygulama açıkken saatin gelmesi · "%100 Whey" gibi ad ve bildirim sesi · "Ayarları aç", izni kapatıp açma · saat kutusu (tekerlek, Sıfırla, "10:00 PM" sığıyor mu).
- Kilit ekranı: uygulama tamamen kapalıyken "Seti tamamla" (kart ilerliyor mu, bildirim geliyor mu) · kilitliyken art arda set, +15 sn, Atla, geri al · süre bitince kart set hâline dönüyor mu · dinlenme kartının ve geniş adanın üst / alt boşluğu · "BİTTİ!" sığıyor mu · "Sıradaki" yazısı · süre bitince titreşim · karta dokununca sıradaki set, setler bitince kaydetme sorusu · küçük iPhone'da geri al oku ile "Seti tamamla" yan yana rahat mı.
- Widget'a dokununca doğru sekme · cam menü (pencere, klavye, Profil, iki tema, iPad, ana ekran düğmeli iPhone, büyük yazıda basılı tutma) · Denetim Merkezi'nden su (açık, kapalı, kilitli) · Türkçe Siri cümleleri · Sağlık izni verilince ve reddedilince · iOS 17'li telefonda widget ve kart · yeni kurulumda bildirim izni ilk açılışta yalnız bir kez.
- Genel: Profil'in en altında sürüm numarası · öğün ekleyip uygulamayı kapatıp açma · barkod ve etiket fotoğrafı · gerçek klavyede set, besin arama, Profil · parmakla set kaydırma · paylaşım kartı · iCloud yedeğinin tarihi · uçak modu.

**1.2 telefonda denenecek:** telefon kilitliyken ve uygulama kapalıyken saatten set · telefonu yeniden başlatıp kilidi açmadan set · saat uygulamasını silip yeniden kurunca planın gelmesi · iPad'de açılış. **Saatte (benzeticide denenemez):** dinlenme titreşimi, Sağlık izinli ve izinsiz, bilek aşağıda · bildirim izni ikinci kez soruluyor mu · nabız geliyor mu · antrenman Sağlık'ta tek ve doğru süreyle mi · AYK+ sürerken Apple Antrenman uygulamasını başlatınca setler sürüyor mu.

**1.3 telefonda denenecek:** İlerleme → Genel'de Apple Sağlık "Aç" (izin penceresi, sayı) · "Ne yedin?"e klavyenin mikrofonuyla söyleme · değişim fotoğrafı: kamera ve galeri (HEIC, 48 MP), kamera iznini reddetme, fotoğraf açıkken yavaşça yukarı çekip uygulama değiştiriciye bakma (bulanık perde görünmeli), sil → Geri al · Yapay zekâna sor: ChatGPT, Claude ve Gemini'ye kopyala-yapıştır, cevabı önizleme · gerçek etiket fotoğrafı · arama ve "Atla" · gerçek saatte esneme listesi yukarıda.

## Bilinen küçük eksikler

- Saat dilimi değişince hatırlatma, uygulama bir kez açılana kadar eski saate göre gelir.
- Arkadaşın programı sona eklenir, sıradaki gün dönüşüne de girer ("+ Yeni gün" gibi).
- Görseller (yanlış öğretmez): 11 dizler sehpanın üstünde; 36 bitişte dirsekler fazla bükük; 82 çekişte gövde biraz kalkıyor; 91 omuz başı da boyalı; 170'te ok yok, sap iki pozda farklı; 122 ve 168'de kasın çevresinde açık hale; 196, 251 (sağ poz) ve 276'da duvar koyu temada görünmüyor.

## Geçerli kararlar

- Unutulan setler ertesi sabah serbestçe işaretlenir; uygulama gün sormaz, kayıt işaretlendiği güne yazılır. O gün widget "Bugün tamam" der, antrenman hatırlatması gelmez.
- 1.1 kademeli değil, herkese birden yayınlanır. Çin mağazasıyla ilgilenilmiyor. Uygulama Swift ile baştan yazılmıyor.
- Kullanıcıların hangi özelliği kullandığı bilinmez (uygulama veri toplamaz); gereksiz özellik arkadaşlara sorularak bulunur.

## Durdurulan

- **Figür ve hareket videoları (kullanıcı kararı, 27 ve 28 Aralık):** uygulama ve mağaza bitince ilk iş. Dönülünce temel, gerçek kaslı yeni model (`scripts/animasyon/kas/BENIOKU.md`); eskisi 3. tur (16 numaralı video; betikler `d020f0d`). En beğenilen görünüm 6 numara (Flow); 22 ve 25 numaranın notu alınmadı. Ayrıntı yukarıda, 6. maddedeki "Figür" satırlarında.
- **Hareket animasyonları (3D figür):** 16 Aralık 2026'da kullanıcı durdurdu. Betikler `scripts/animasyon/`. Ücretli video yolu (Higgsfield, yaklaşık 65–125 $) maliyet yüzünden iptal; uygulama para kazanırsa yeniden bakılabilir.

## Tekrar sorulabilir

- Makinede büyük kademe sıçramasında önce tekrar artırma önerisi · iPhone–iPad eşitleme (iCloud) · karttan plank sayacı.

## İstenmedi (yeniden önerme)

- Yakılan kaloriye göre değişen günlük kalori hedefi.
- Antrenman saatine göre öğün kaydırma.
- Sağ ve sol tarafı ayrı kaydetme (28 Aralık).
- Pişmiş / çiğ dönüştürücü ("şimdilik olmasın").
- Diğerleri: `CLAUDE.md` §8.
