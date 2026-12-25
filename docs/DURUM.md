# AYK+ — Güncel durum

Son güncelleme: 25 Aralık 2026. Yalnız bugünü ve bekleyen işleri anlatır, her işin sonunda güncellenir. Biten iş buradan çıkar, `docs/SURUM-GECMISI.md`'ye yazılır.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0.1 (içinde v96) | 24 Aralık 2026 |
| Web sürümü (GitHub Pages, `main` = cbcb850) | v98 | 24 Aralık 2026 |
| App Store 1.1 (v97 + v98, derleme 9) | **İncelemede** (24 Aralık'ta gönderildi); onaylanınca kendiliğinden herkese yayınlanır | — |

## Bekleyen işler (sırayla)

1. **1.1'in sonucu:** Reddedilirse düzeltme `main`'den çıkar, bu yüzden `main` temiz tutulur. Ret kod değil bilgi isteği de olabilir: 1.0, 7 Aralık'ta 2.1 ile reddedildi (cihazda ekran kaydı + 7 cevap istendi); kullanıcı kayıt göndermemeyi seçti, cevaplar yazıyla verildi. Yine istenirse kullanıcıya sor. Yayına girince aşağıdaki telefon listesi denenir.
2. **1.2: Apple Watch** (dal `v99-saat`). Plan ve kararlar `docs/PLAN-watch.md`, kod kuralları `.claude/rules/saat.md`.
   - 1–7. adımlar bitti (derleme 10: çekirdek testleri 41/41, bütün ekranların görüntüsü çekildi, değişenlere bakıldı).
   - 8. adım bitti (derleme 11: kadran kısayolu, çift dokunma, karttan geçiş derlendi, görüntülerine bakıldı).
   - **9. adım bitti (25 Aralık):** beş denetçi baktı; bulgular ve kullanıcının onayladığı beş kullanım önerisi kodlandı. Derleme 14 başarılı, `test:hepsi` 198/198 (derleme 13'te; sonra yalnız saatin Sağlık ekranı değişti). Yayın adımları ve metin taslakları: `docs/YAYIN-1.2-adimlar.md`. **Saat ekranları, "Yenilikler" metni ve genel plan onaylandı (25 Aralık).** Sürüm numarası v99 / 1.2 yapıldı. **Sürüm öncesi kontroller (25 Aralık, v99):** `test:hepsi` 198/198 (`v57_anim2` WebKit'te ikinci denemede), `sim` 100/100, `sim:zaman` sorunsuz, `sim:dokunma` 11/12 (10. kullanıcıda bir dokunuş zaman aşımı; tek başına tekrarda sorunsuz), `kontrol`: tek beklenmeyen fark aydınlık `g-paylas` (önizleme çizilmeden çekilmiş; 20 açılışın 20'sinde resim geldi). **Mağaza görüntüleri, güncellemeler bitince tamamen baştan yapılacak (kullanıcı kararı, 25 Aralık);** hazırdaki saat görüntüleri 1.2'ye geçici olarak konur (onaylandı). Sağlık açıklamasında tek "Devam" düğmesi var (kullanıcı kararı, 25 Aralık).
   - Yayın adımında (10, onayla): saat ve kadran için iki App ID + profil, App Group ikisinde, HealthKit yalnız saatte; `ios-testflight` akışında yalnız iki profil adı eksik.
   - Gerçek saatte denenecek: titreşim, nabız, Sağlık kaydı, kadranın üç biçimi (tek renkli kadranda da), saat yeniden başlayınca kadran, antrenman telefonda bitince kadranın ne zaman değiştiği, çift dokunma (yalnız set ekranında), karttan saatte açılma.
   - Dal, saat uygulamasının Apple profili Codemagic'e eklenmeden `main`'e girmez: `ios-testflight` imzada durur, acil iPhone düzeltmesi de çıkamaz.
   - Kararlar: tasarım A "Sayı önde", animasyonlu · esneme ekranları ve özetteki "Esneme · 8 dk" düğmesi 1.3'te, elektrik mor · öndeki hareket yarımken son hareket bitince dinlenme başlar · deneme yayından sonra sahibinin saatinde (watchOS 27.2.1).
   - 1.2 ile ayrıca: küçük animasyonlar, 90/90 Hip Switch görseli (190), Mobilite'de elektrik mor, telefondaki dört eski hatanın düzeltmesi.
3. **Kodu gizleme:** 1.1 birkaç gün sorunsuz çalışınca, onayla. Depo gizli olur; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` durur, adresler aynı kalır. Yeni depoya `index.html` konmaz: telefondaki eski web uygulaması onu açar ve verilere ulaşılamaz. Adımlar `docs/YOL-HARITASI-appstore.md`. Sahibin web verisi yedekli.
4. **Onayla silinebilir:** `v98-derleme` dalı; Codemagic'teki geçersiz `ayk_appstore` ve `ayk_sayac` profilleri (geçerli olanlar `ayk_appstore_v98`, `ayk_sayac_v98`).
5. **Abonelik (Pro):** plandan çıktı, fikir olarak duruyor; kullanıcı sayısı çok artarsa (kullanıcı kararı, 25 Aralık). Web sürümünün geleceği o zaman konuşulur.

6. **1.4: "Yapay zekâna sor" (kullanıcı onayladı, 25 Aralık; 1.3 esneme sürümünden sonra).** Sunucu ve hesap yok: soru ve kullanıcının seçtiği veri, telefonundaki kendi yapay zekâ uygulamasına (ChatGPT, Claude, Gemini) gider; cevap yapıştırılır, önizlenir, onayla eklenir. Antrenman, beslenme, ilerleme ve mobilitede olacak. Örnekler masaüstünde `AYK+ Yapay zekâ örnekleri`; yeni sekmelerin örneği beğenilmeden kod yok.
   - Açık karar: gelen program sona mı eklensin, eskisinin yerine mi geçsin (öneri: kullanıcı her seferinde seçsin).
   - Fikir: Kestirmeler köprüsü (AYK+ eylemleri + "Ask ChatGPT" / "Ask Claude") kopyala-yapıştırı kaldırabilir; gerçek iPhone'da denenmedi.
   - Tam bağlantı (Yol B: sunucu, hesap, KVKK) fikir olarak duruyor; sunucu gideri düşük (tahmini 100.000 kullanıcıda ayda 90–250 $), asıl yük güvenlik ve hukuk.
   - Form takibi: kullanıcı hem hareket tekniğini hem vücut değişimini istiyor (25 Aralık); kapsamı ve sürümü konuşulacak.
   - Video denemesi (kullanıcı istedi): Google Flow, Pro planındaki krediyle, 3 sn = 9 kredi; kareler `build/video-deneme/`. Gemini sohbeti üç istekte de video vermedi.
7. **Büyük cila (kullanıcı kararı, 25 Aralık):** bütün geliştirmeler bitince, çok sayıda ajanla (ultracode) eksikler, animasyonlar, pratiklik ve yaratıcı öneriler taranır. Önce liste ve örnekler, kullanıcı seçince kod.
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

## Bilinen küçük eksikler

- Saat dilimi değişince hatırlatma, uygulama bir kez açılana kadar eski saate göre gelir.
- 320 px ekranda yazı boyutu "En büyük" iken alt menü yazıları birbirine değer.
- Arkadaşın programı sona eklenir, sıradaki gün dönüşüne de girer ("+ Yeni gün" gibi).
- Görseller (yanlış öğretmez): 11 dizler sehpanın üstünde; 36 bitişte dirsekler fazla bükük; 82 çekişte gövde biraz kalkıyor; 91 omuz başı da boyalı; 170'te ok yok, sap iki pozda farklı; 122 ve 168'de kasın çevresinde açık hale; 196, 251 (sağ poz) ve 276'da duvar koyu temada görünmüyor.

## Geçerli kararlar

- Unutulan setler ertesi sabah serbestçe işaretlenir; uygulama gün sormaz, kayıt işaretlendiği güne yazılır. O gün widget "Bugün tamam" der, antrenman hatırlatması gelmez.
- 1.1 kademeli değil, herkese birden yayınlanır. Çin mağazasıyla ilgilenilmiyor. Uygulama Swift ile baştan yazılmıyor.
- Kullanıcıların hangi özelliği kullandığı bilinmez (uygulama veri toplamaz); gereksiz özellik arkadaşlara sorularak bulunur.

## Durdurulan

- **Hareket animasyonları (3D figür):** 16 Aralık 2026'da kullanıcı durdurdu. Betikler `scripts/animasyon/`. Ücretli video yolu (Higgsfield, yaklaşık 65–125 $) maliyet yüzünden iptal; uygulama para kazanırsa yeniden bakılabilir.

## Tekrar sorulabilir

- Makinede büyük kademe sıçramasında önce tekrar artırma önerisi · iPhone–iPad eşitleme (iCloud) · karttan plank sayacı.

## İstenmedi (yeniden önerme)

- Yakılan kaloriye göre değişen günlük kalori hedefi.
- Antrenman saatine göre öğün kaydırma.
- Pişmiş / çiğ dönüştürücü ("şimdilik olmasın").
- Diğerleri: `CLAUDE.md` §8.
