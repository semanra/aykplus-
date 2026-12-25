# Tasarım: AYK+ Apple Watch uygulaması (App Store 1.2, v99)

24 Aralık 2026, son değişiklik 25 Aralık. Dal: `v99-saat` (GitHub'da ayrı dal). 1–5. adımlar bitti; Swift çekirdeği ve telefon kutusu Codemagic'te derlendi. 6. adımın (saat ekranları) kodu yazıldı, derlenmeyi ve görüntüleri bekliyor.

Bu belge dört uzmanın birbirinden habersiz hazırladığı raporlardan ve ana oturumun kararlarından oluşur: salon kullanıcısı, antrenman uzmanı, veri bekçisi, iPhone denetçisi. Beşinci bir göz belgeyi baştan okudu; bulduğu çelişkiler §4'te kapatıldı. "(denendi)" bugünkü telefon kodunda çalıştırılıp görüldü demektir.

**Kullanıcının kararları (24 Aralık):** saat antrenmanı yürütür, telefon asıl kayıttır · yalnız kart göstermek ve telefonsuz bağımsız uygulama elendi · Apple Sağlık ile çalışsın ama veriler karışmasın, bozulmasın · gerçek saatte denemeyi yayından sonra kendisi yapacak · fikir ve kararlar ekipten, "hatasız bir şey yapalım".

## 1. Amaç ve ölçüt

Telefon dolaptayken antrenmanı bilekten yürütmek; hiçbir set kaybolmasın, iki kez yazılmasın, yanlış yere yazılmasın.

**Bitti:** (a) §11'deki bütün otomatik testler geçer, (b) saat benzeticisinde baştan sona antrenman ve ekran görüntüleri temiz, (c) yayından sonra sahibi iki gerçek antrenmanda (telefon yanında / uzakta) eksik, çift veya yanlış set görmez.

## 2. Kapsam

| 1.2'de | Sonra (1.3 fikri) | Hiç |
|---|---|---|
| Antrenmanı başlat / sürdür / bitir; telefonda başlayanı saatte sürdürme ve tersi | Su ekle, kalan kalori | Öğün kaydı, besin arama |
| Set tamamla, geri al, **biten seti düzelt** | Saatte hareketi başka hareketle değiştirme | Grafikler, program düzenleme |
| Kilo / tekrar değiştirme; "+ Set", "+ Isınma" | Bilekte rekor bildirimi | Esneme rutini düzenleme (telefonda) |
| Başka harekete geçme (alet dolu) | Yan başına plaka; **esneme** (aşağıda) | Saatten antrenman silme |
| Isınma, süperset, drop, tükeniş, süreli set, kardiyo | Akıllı Yığın'a özel görünüm | Nabza göre yönlendirme |
| Dinlenme sayacı, titreşim, +15 sn, Atla | | Yakılan kaloriye göre hedef değiştirme |
| Hareket notu, hedef aralığı, geçen seferki değer, koç önerisi | | |
| Zorluk seçimi (Kolay / Orta / Zor / Tükeniş), isteğe bağlı | | |
| Apple Sağlık'a yazma ve canlı nabız, isteğe bağlı | | |
| Kadran kısayolu | | |

Saatte hareket değiştirme sonraya kaldı: set yapılmış hareket ikiye bölünüyor (`33-kutuphane.js:314`); ilk sürümün riskini büyütür. "Başka harekete geç" alet dolu durumunu çözer.

**Esneme (kullanıcı sordu, 24 Aralık):** ekip "hiç" demişti; geri alındı. Rehberli esneme bileğe çok uygun: gözün telefonda olamaz, taraf değişimini titreşim söyler. Verisi de kolaydır: yalnız "bu hareket bugün yapıldı" (`mobilityLog` zaten her adı günde bir kez tutar), çift gelse de zarar vermez. Kapsam: kayıtlı rutini başlat, süre / taraf / tekrar, bitiş; rutin düzenleme telefonda. **Karar (kullanıcı, 25 Aralık):** ekranlar (görsel 8) onaylandı, esneme **1.3'te** gelir; rengi elektrik mor `#A364FF`. Kaydedilmiş özetteki "Esneme · 8 dk" düğmesi de onaylandı, esnemeyle birlikte 1.3'te çıkar; 1.2'de özette yalnız "Tamam" vardır, ana ekranda "Esneme" düğmesi yoktur.

## 3. Ekranlar ve davranış

```
 ANA                  SET                   DEĞER                DİNLENME             ÖZET
┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│ Sıradaki       │  │ Set 2/4  24:10 │  │ Kilo           │  │ Dinlenme  ♥118 │  │ ÜST VÜCUT A    │
│ ÜST VÜCUT A    │  │ Bench Press    │  │                │  │     1:24       │  │ 18 set  52 dk  │
│ 6 hareket ~55dk│  │  80 kg × 8     │  │  [−] 82,5 [+]  │  │ Yaptın 80 × 8 ›│  │ 6.240 kg       │
│                │  │ Hedef 8–12     │  │                │  │ Sırada 80 × 8  │  │ ★ Bench 82,5×8 │
│ [  Başlat   ]  │  │ Geçen 77,5 × 9 │  │ [   Tamam   ]  │  │ [+15]  [Atla]  │  │ [   Kaydet  ]  │
│ Başka gün ›    │  │ [  Tamamla  ]  │  │                │  │                │  │ telefona geçti │
└────────────────┘  └────────────────┘  └────────────────┘  └────────────────┘  └────────────────┘
        Set ekranından sağa kaydır: Hareketler listesi · + Set · + Isınma · Bitir
```

1. **Ana:** "Sıradaki: gün adı". "Dinlenme günü" yazmaz (`dayType` beslenmenin ayarıdır, antrenmanda gün sırası vardır). Plan hiç gelmediyse: "Telefonda AYK+'ı bir kez aç."
2. **Set:** hareket, set no, kilo × tekrar, "Hedef 8–12", "Geçen 77,5 × 9". İlk sette hareketin notu tek satır ("koltuk 4"). Koç önerisi varsa ilk setten önce "82,5 dene" düğmesi; dokunulmadan uygulanmaz. Nabız bu ekranda YOK.
3. **Tamamla:** set önce saatin diskine yazılır, sonra titreşim ve dinlenme ekranı. İlk 3 saniyede ikinci basış sayılmaz (Atla / geri aldan sonra 1 sn, 1.1 kuralı).
4. **Değer değiştirme:** teker, sayıya DOKUNULMADAN hiçbir şeyi değiştirmez; 5 sn dokunulmazsa kilitlenir. `− / +` aletin adımı, teker ince ayar:

   | Alet | − / + | Teker |
   |---|---|---|
   | Kademesi tanımlı makine / dambıl (`10-…js:64`) | sonraki kademe | sonraki kademe |
   | Bar, plaka, kademesiz makine | 2,5 kg · 5 lb | 0,5 kg · 1 lb |
   | Dambıl (kademesiz) | 2 kg · 5 lb | 0,5 kg · 1 lb |
   | Vücut ağırlığı | "Vücut" → 2,5 kg · 5 lb | 0,5 kg · 1 lb |

   Tekrar 1; süre 5 sn; kardiyo 1 dk. Adım var olan değere EKLENİR, yuvarlanmaz. Yeni kilo telefondaki gibi sonraki aynı tür setlere geçer. Koçun artış adımı (`autoInc`, bacakta 5 kg) burada kullanılmaz.
5. **Dinlenme:** büyük süre, yan yana iki kutu: "Yaptın 80 × 8" (dokun → tekrar seçili açılır, düzelt veya geri al) ve "Sırada 80 × 8" (dokun → sonraki setin kilosu); ikisinde de sayaç sürer. Başka harekete geçiliyorsa adı altta yazar. `+15`, `Atla`. Dinlenme 60 sn ve üstündeyse son 10 sn'de bir hafif dokunuş; bitince BİR güçlü titreşim, tekrar yok; "Dinlenme bitti" yazar ("Başla!" değil). Sonra set ekranı kendisi gelir ve nötr renkte "+0:35" sayar.
6. **Zorluk:** hareketin son çalışma setinden sonraki dinlenmede dört seçenek; cevap beklemez, seçilmezse kaydedilmez. Telefonda bunun ayarı yoktur (soru orada da hep görünür), saatte de hep sorulur. Antrenmanın en son setinden sonra dinlenme olmadığı için orada sorulmaz.
7. **Alet dolu:** listeden seçilen harekette, bitene kadar KALINIR; sonra programdaki ilk eksik harekete dönülür. "Seti atla" vardır.
8. **Süperset:** tur içinde dinlenme yok, "Şimdi: Row" ve hafif dokunuş. **Drop:** sayaç yok, "Kiloyu düşür". **Isınma:** "Isınma 1/3", dinlenme en çok 60 sn, "Isınmayı geç".
9. **Süreli set:** Başlat → 5 sn hazırlık → sayım; hedefte titreşim, sayım sürer; "Bitti" gerçek süreyi yazar. **Kardiyo:** geçen süre ve nabız; "Bitti" dakikayı yazar, km ve eğim telefonda.
10. **Çift dokunma hareketi** yalnız "Tamamla"yı çalıştırır; Atla, Kaydet ve değer ekranında çalışmaz.
11. **Bitirme:** son setten sonra özet kendisi gelir; yarıda "Bitir → 9 set kaydedilsin mi?". Yalnız ısınma yapıldıysa saat bunu söyler. "Programda da kalsın mı?" sorusu saatte sorulmaz, "yalnız bugün" sayılır. Özet: set (eksikse 15/18), süre, tonaj (kardiyoda dakika), varsa rekor. Ortalama nabız yok.
12. **Durum açık yazılır:** "Telefona geçti" / "18 set telefonu bekliyor" / "Son bilgi 18:05".
13. **Unutulan antrenman:** 20 dk işlem yoksa bir kez sorar; yanıt yoksa Sağlık oturumu son setin saatinde kapanır. AYK+ kaydı açık kalır, silinmez, kendiliğinden kaydedilmez.
14. **Set sırasında bileğe hiçbir şey gelmez:** kutlama, soru, nabız uyarısı yok.

Saat her zaman siyah zemin, turkuaz vurgu. Hep açık ekranda animasyon ve dolgu yok, nabız gizli.

### Görsellerden sonra kesinleşenler (24 Aralık; **kullanıcı A'yı seçti**)
Örnekler: Masaüstü `AYK+ Saat örnekleri` (altı görsel; A Sayı önde · B Ekranın kendisi düğme · C Set listesi). Aşağıdakiler görsellerdekinden farklıysa BURASI geçerlidir.
- **Tek onay:** yarıda bitirirken sorudaki "Kaydet" kaydeder, ardından gelen özette yalnız "Tamam" vardır. Son setten sonra kendiliğinden gelen özette "Kaydet" vardır.
- **"Telefona geçti" yalnız Kaydet'ten sonra** yazar; önce yazarsa antrenman kaydedildi sanılır (görsel 3'te böyle çizildi, yanlış).
- Hareket listesine dinlenme ekranından da geçilir (sol üst ok); dolu alet en çok dinlenirken fark edilir.
- Sağ üst köşe sistem saatinindir: geçen süre ve "+0:35" "Hedef" satırının sağına, nabız dinlenmede sayacın (yer yoksa çubuğun) yanında durur. "82,5 dene" görünürken ikisi de gizlenir.
- **Dokunma alanı 44 pt kuralı 40 mm'de de geçerli:** Kilo / Tekrar seçicisi 40 mm'de yoktur (dokunulan sayı açılır); süpersetteki "Yaptın" 40 mm'de listeye taşınır; dinlenmede "Yaptın" ve "Sırada" yan yana iki kutudur.
- Sığmayınca gizleme sırası: Süperset yazısı / özetteki gün adı → "Hedef" → set çizgileri. Kilo, tekrar ve düğmeler hiç gizlenmez (`ViewThatFits`).
- Sağlık'a yazma açılınca Profil'deki "Yalnız okur, Apple Sağlık'a bir şey yazmaz" cümlesi ve `privacy.html` değişir.
- Drop set, esneme ve düzeltilmiş ekranlar çizildi (görsel 8, 9; oynayan örnek 7).
- **Yapılan seti düzeltme ve kilo değiştirme her boyda aynı:** iki sayı yan yana, dokunulan değişir; ayrı Kilo / Tekrar seçicisi yok (30 pt kalıyordu).
- 40 mm'de başlık "Süre bitti" ("Dinlenme bitti" sistem saatine biniyor). Drop sette kilo yazısının dokunma alanı 44 pt'ye büyütülür.
- Esneme önerisi günün planıyla telefondan gelir (saat hesaplamaz); kaydedilmiş özette ve rutin listesinin ilk satırında durur.
- Büyük harf çevirisi dile göre yapılır (yoksa "SWİTCH").

## 4. Veri: iki defter, tek yön

**Asıl kayıt yalnız telefondadır.** Saat "şu set şu değerle, şu saatte yapıldı" diye haber verir. Ekranda görünen = telefonun son planı + telefonun henüz işlemediği haberler; geç gelen eski plan bu yüzden bir seti geri alamaz.

Yeni alanlar: `ex.id`, `s.id`, `s.at` (✓ anı), `s.vt` (değer anı), `tmp` (karttan eklenen, bugünlük) ve `state.watch` (`ep`, `seen`, `open`, `done`, `wait`, `box`, `same`; açıklaması `62-saat.js` başında).

**1.1'in kilit ekranı düzeni saate OLDUĞU GİBİ bağlanmaz (denendi):** biten antrenmana geç gelen set onu yeniden açıyor; ısınma silinip set eklenince 80×8 için gelen ✓ 85×5'e yazılıyor; başka gün sürerken istek kayboluyor; 200 istekten sonra aynı istek ikinci kez işleniyor.

### Saat → telefon
- Zarf `{ v, w: saat kimliği, ep: kayıt kimliği, ops: [...] }`. Hepsinde artan sıra no `n`, antrenman kimliği `sid`, an `at`. İşlemler: `start`; `set` (değer ve / veya ✓: tamamlama, düzeltme, geri alma, yalnız kilo değiştirme); `add` (+Set / +Isınma); `skip` (seti atla); `effort`; `finish`; `leave` (yalnız saatin oturumu kapanır, hiçbir set silinmez).
- `set` "çevir" değil "**şu hâle getir**" demektir ve bütün değerleri taşır (kg, tekrar, sn, dk, bilerek 0 işareti, eski değer) ve dinlenmenin bitiş anı.
- `finish` başlangıç, bitiş ve **yapılan bütün setlerin tam listesini** taşır; aradaki kayıp onarılır, program değişmiş olsa da antrenman kaydolur.
- Her gönderim onaylanmamış BÜTÜN işlemleri taşır; telefon `n` sırasıyla, her birini bir kez işler (`state.watch.seen = [{ w: saat, n }]`). Paket kuyruğun başını (`first`) da söyler: telefonun sayacı yedekten dönüşle geride kaldıysa aradaki eksik "zaten işlenmiş" sayılır, kuyruk kilitlenmez. **`n` hiç baştan başlamaz**, kayıt kimliği (`ep`) değişince de sürer: baştan başlasaydı yeni işlemler "işlenmiş" sayılıp onaylanırdı (denendi). Diskini kaybeden saat yeni kimlik (`w`) alır.
- Yollar: `transferUserInfo` (Apple teslimi ve sırayı garanti eder) + telefon yakınsa `sendMessage` (uygulamayı arka planda uyandırır).
- Silinme sırası: saatin diski → telefonun kutusu (Swift, işlem başına dosya) → `state` diske yazıldı → telefon "kayda geçti" der → saat siler. "Ulaştı" bilgisi silmeye yetmez.

### Telefon → saat
- `{ v, ep, pv, at, ack, dil, birim, sıradaki gün, açık antrenman, bütün günler }`; `updateApplicationContext`, JSON metin olarak. Bütün günler gider ki telefonsuz ikinci antrenman yapılabilsin. Kilo hep kg. Her harekette not (`nt`), hedef (`gl`), − / + adımı (`st`), kademeler (`lv`, programdaki kilonun çevresinden 40 değer) ve koç önerisi (`sg`), her sette geçen seferki (`pv`) gider. Boy: normal program 16 KB, 7 gün × 12 hareket 36 KB; 40 KB'ı aşınca sırada olmayan günlerin yalnız ek bilgileri çıkar.
- **Gitmez:** besin, vücut kilosu, ölçü, hedef, tam geçmiş, iCloud bilgisi, Sağlık sayısı. Hareketin kısa notu gider (madde 3.2; veri bekçisi "not gitmesin" demişti: not kullanıcının kendi saatine gider, dışarı çıkmaz, faydası büyük).

### Antrenman oturumu (telefonda yeni kayıt)
Bugün "antrenman sürüyor mu" yalnız ✓'lerden ve tek bir başlangıç saatinden anlaşılıyor. İki cihazla bu yetmez; her antrenmanın kimliği (`sid`) ve hâli tutulur:
- **Açık:** `sid`, gün, başlangıç. Telefonda başlayan antrenmanın da `sid`'i olur ve saate gider; iki cihaz aynı kimliği kullanır.
- **Bitti / silindi:** biten ve silinen `sid`'ler saklanır. **Bir `sid` en çok bir kayıt üretir** (`logId` ondan türer): iki yerde "Kaydet" çift antrenman yapmaz. Kaydı silinen antrenmanın silinen setleri geri gelmez; saatte o antrenman sürüyorsa yeni setleri yeni kayıt olur.
- **Bekleyen:** telefonda BAŞKA gün sürüyorsa saatten gelen setler programa ✓ olarak yazılmaz, kendi oturumunda durur; bitince ayrı kayıt olur.
- **Yarıda cihaz değiştirme (kullanıcı sordu, 24 Aralık):** telefon açılınca sıradaki sette, süren dinlenme kaldığı yerden devam eder; telefonda yapılanı saat da izler, tersi de böyle.
- **Setler telefona ulaşmadan telefonda aynı gün başlatılırsa** iki antrenman açılmaz: aynı program günü ve 5 saat içindeyse iki `sid` birleşir, iki taraftaki ✓'ler toplanır, tek kayıt olur.

### Kurallar
1. Kalıcı `ex.id` ve `s.id`; sıra ve set sayısına bağlı kimlik kullanılmaz. Kopyalanan sette / günde yeni kimlik üretilir.
2. Yeri bulunamayan işlem **silinmez**: Antrenman'da "Saatten gelenler" kartında değerleriyle durur (Ekle / Sil).
3. Saatten gelen işlem telefonda açık sekmeyi, pencereyi ve yazılan kutuyu bozmaz. Telefonda ✓'li başka gün yoksa Antrenman saatin gününe geçer (açık menü varsa önce kapanır); varsa geçmez, "Saatte Üst Vücut A sürüyor" yazar.
4. Başka gün sürerken biten saat antrenmanı ayrı kayıt olur.
5. Aynı set iki yerde değişirse **✓ ve değer ayrı ayrı** zamanlanır: değerde saati yeni olan geçerlidir; ✓'yi yalnız açık bir geri alma kaldırır. Kilonun sonraki setlere kendiliğinden geçmesi zaman damgası yazmaz.
5a. `finish` listesi telefondaki ✓'lerle **birleştirilir**, yerine geçmez; listenin kapsadığı "Saatten gelenler" satırları kalkar.
5a-2. **Denetimden sonra kesinleşenler (24 Aralık):** Aynı gündeki aynı set kimliği, hareketin adı telefonda değişmiş olsa da aynı settir (o harekette yapılmış set varsa). Telefonda silinen yapılmış set "Bitir" ile geri gelmez. 5 saatten eski başlangıçlı antrenman programa ✓ koymaz: bitmişse kendi gününe yazılır, yarımsa kartta sorulur. Karttan eklenen set / hareket bugünlüktür, program değişmez. Kayıtta düzeltilecek set eski değerinde değilse hiçbir şey yazılmaz, söylenir. İki cihazda ayrı başlayıp birleşen antrenmanın kimlik eşleşmesi kalıcıdır (`same`). Saatten set gelince daha eski "Geri al" düşer; dinlenme ve atlama düşürmez. **Silinen şey işaretin kendisidir** (set + işaret anı): yalnız o işaret geri gelmez; aynı set yeniden yapılırsa, başka antrenmanda yapılırsa ya da kullanıcının hiç görmediği bir işaretse gelir veya sorulur (set kimlikleri her hafta aynıdır). Antrenman sürerken yeri telefonda başka değerle dolu olan set için kart "Ekle" değil "Düzelt" der. Telefonun kaydı hiç okunamıyorsa (yeniden başlatılmış, kilidi açılmamış) saat kabul edilmez, set onaylanmaz, hiçbir yere yazılmaz; uygulama ekrana gelince kayıt yeniden yüklenir. Saatte "bırak" denip aynı güne dönülürse antrenman kaldığı yerden sürer. Telefonda aynı gün BAŞKA bir antrenman sürüyorsa onun ✓'leri ve kiloları saate karışmaz. **Saatteki "Geri al" yalnız saatin gördüğü işareti kaldırır** (`ma` = o işaretin anı); telefonda sonradan konan ✓ durur. Bekleyen bir setin iki bildirimi gelirse sonra yazılan değer geçerlidir (iki saatin paketleri sıra değiştirebilir). Saat kullanılıyorsa telefonda bitirilen her antrenmanın kimliği ve kayda giren işaretleri not edilir; yedekten dönüşten sonra saatin eski listesi bunları yeniden sormaz.
5b. Telefonda kaydedilmiş antrenmana sonradan gelen set geçmişi sessizce değiştirmez: kartta "Bench Press 80 × 8 · dünkü Üst Vücut A'ya ekle / sil" diye durur.
5c. Saatteki "9 set kaydedilsin mi?" sorusunda öteki düğme "Devam et"tir; hiçbir yol setleri silmez.
5d. Kilit ekranı kartı da kalıcı `s.id`'ye geçer; kartın ve saatin istekleri tek sırada, `at` sırasıyla işlenir.
6. Gün ve süre `finish.at` ve başlangıçtan yazılır; telefon iki gün sonra açılsa da doğru.
7. `finish.at`'ten sonra telefonda ✓ varsa kendiliğinden bitirilmez, sorulur.
8. Yedekten dönüş / sıfırlama `state.watch.ep`'i yeniler; eski kimlikli istek kendiliğinden işlenmez, karta düşer.
9. Kayıt salt okunursa veya kurulum bitmemişse istek alınmaz, onaylanmaz.
10. Sınırlar: kg 0–1000, tekrar 0–500, ad ≤ 60 karakter, `at` en çok şimdi, tür listeden; metinler `esc()`.
11. `DATA_VER` 8 kalır: yeni alanlar isteğe bağlı, eski biçim çevrilmez.

### Koddaki çekirdek
`markSetDone` → `woSetDone`, `carrySetKg` → `woCarry`, `finishAndLogWorkout` → `woFinish` (sorusuz, penceresiz) + `woLogFromList`. **Ayırma yapıldı (24 Aralık, `61-antrenman-cekirdek.js`), davranış değişmedi:** eski ve yeni derleme aynı rastgele antrenmanlarla karşılaştırıldı, 10.800 adımda kayıt birebir aynı. `woLogFromList` 4. adımda yazılacak. Dinlenme ve sıra kuralı Swift'te ikinci kez yazılır; iki dil aynı örnek dosyasıyla test edilir.

## 5. Apple Sağlık: karışmaz

| Yön | Ne |
|---|---|
| Saat → Sağlık | Yalnız antrenman (tür, başlangıç, bitiş, saatin ölçtüğü nabız ve enerji) ve bizim kimliğimiz. Telefon ASLA yazmaz: tek yazan olduğu için çift kayıt olmaz |
| Sağlık → ekran | Canlı nabız, bugünkü aktif enerji: yalnız gösterilir |
| Sağlık → AYK+ kaydı, yedek, iCloud | **Hiçbir şey** |
| AYK+ → Sağlık | Hareket adı, kilo, tekrar, kendi kalori tahminimiz **gitmez** |

- Apple her kayda hangi uygulamadan geldiğini kendisi yazar; bir uygulama yalnız KENDİ yazdığını silebilir. AYK+ başkasının kaydını bozamaz, Sağlık da AYK+ kaydına ulaşamaz.
- Ayar isteğe bağlı: saatte ilk başlatmada "Antrenmanlarını Apple Sağlık'a yaz ve nabzını göster?" Reddeden, ya da Apple'ın Antrenman uygulamasını kullanan için oturumsuz çalışır (titreşim bildirimle gelir). Sonradan telefondan değiştirilir.
- Tür: kuvvet veya karışık gün geleneksel kuvvet; bütün hareketler karınsa çekirdek; yalnız kardiyoysa hareketin türü, birden çoksa (ve yüzmede: Apple havuz boyu ister) karışık kardiyo. Çalışma seti yoksa Sağlık'a yazılmaz.
- Set akışı oturuma BAĞLI DEĞİL: oturum açılmaz, kesilir veya başka uygulama alırsa setler sürer. Çökerse oturum kurtarılır.
- Nabız yalnız dinlenme ve kardiyo ekranında, küçük. **Yasak yazılar:** "toparlandın", "hazırsın", "nabzın düştü, başla", "güvenli nabız", yağ yakma bölgesi, azami nabız.
- Kullanıcıya: "Süre dinlenmeleri de içerir. Kalori saatin tahminidir, kuvvet antrenmanında belirgin şaşabilir; AYK+ hedefini değiştirmez. AYK+'da sildiğin antrenman Sağlık'ta kalır." (EN: "Duration includes rest. Calories are your watch's estimate and can be well off for strength training; they don't change your AYK+ calorie target. Workouts you delete in AYK+ stay in Health.")
- **Dürüst sınır:** aynı antrenman ayrıca Apple'ın Antrenman uygulamasıyla da kaydedilirse Sağlık'ta iki antrenman görünür. İki uygulama aynı anda oturum açamaz.
- Değişecek yazılar: `Info.plist` ve iki `InfoPlist.strings`, `privacy.html`, Profil'deki not, mağaza metni, inceleme notu.

## 6. Dinlenme titreşimi: kim haber verir?

- Set saatten geldiyse yalnız saat titrer; telefon bildirimi (7001) kurulmaz.
- Set telefondan geldiyse 7001 kurulur; saat "ben titreteceğim" derse iptal edilir. Yanıt yoksa kalır: iki titreşim, hiç titrememekten iyidir.
- Oturum varken saat kendisi titretir, 3 sn sonraya yedek bildirim kurar ve titreşince iptal eder. Oturum yokken yalnız bildirim.
- **Söz geri alınabilir (25 Aralık):** saat titreyemeyecek olursa (oturum kesildi, izin kapandı) `buzz d: 0` yollar, telefon bildirimini kurar. Telefonda ±15'e basmak ve saatte "Antrenmandan çık" da sözü düşürür. Böylece en kötü ihtimalde ikisi de haber verir.
- Kesilen Sağlık oturumu o antrenmanda yeniden açılmaz (başka uygulamanın antrenmanı yarıda kesilirdi); oturum yalnız uygulama ekrandayken açılır.
- Kilit ekranı kartı saatten gelen setle ilerler (`AykLiveCore`'a seti kimliğiyle çıkaran yeni yol). Antrenman saatten başladıysa kart, telefon açılınca çıkar.

## 7. Teknik kararlar

- `AykSaat` = `com.aykplus.app.watchkitapp`; o temiz derlenince `AykSaatKadran` = `com.aykplus.app.watchkitapp.kadran`. İkisine birer App ID ve profil; HealthKit yalnız `AykSaat`'ta.
- **En düşük watchOS 11** (Series 6, SE 2, Ultra ve sonrası). Kesinleşti: sahibinin saati watchOS 27.2.1 (model söylenmedi; ekranlar bütün boylara göre yapılır).
- Saatin kuralları saf Swift bir çekirdekte: işlem + an → yeni durum + yapılacaklar. Önce disk, sonra titreşim ve gönderim. Dosya atomik yazılır, bir yedeği vardır; bozuk dosya silinmez, kenara alınır. Yedeğe dönülürse saat yeni bir kimlik (`w`) alır; yoksa aynı `n` iki ayrı set için kullanılırdı.
- `WCSession` telefonda `AppDelegate`'te kurulur (arka plan açılışında sayfa ve eklentiler yüklenmeyebilir). `AykWatchInbox` Canlı Etkinlikler'den bağımsızdır. `AykWatchPlugin` yalnız köprü.
- **32 bit:** Series 6–8 ve SE 2'de `Int` 32 bittir; milisaniye zamanı `Int` yapan kod o saatlerde çöker, benzeticide görünmez. Zaman hep `Double` / `Int64`; `ios_proje.py` saat dosyalarında bunu, `!`, `try!` ve `fatalError`'ı yakalar.
- `codemagic.yaml`: kontrol derlemesinden `-sdk iphoneos` kalkar; Xcode sürümü 1.2 boyunca sabitlenir. Saat hedeflerinde `SDKROOT = watchos`, `TARGETED_DEVICE_FAMILY = 4`, `SKIP_INSTALL = YES`.
- Hazır Capacitor saat eklentisi kullanılmaz.
- **Kaçış yolu:** saat bölümünü paketten çıkaran betik ve "saatsiz" derleme. Saat yüzünden iPhone güncellemesi beklemez. Saat uygulaması yoksa telefon kodu hiçbir şey yapmaz.

## 8. Telefonda önce düzeltilenler (24 Aralık, kodlandı)

Hepsi 1.1'de de olan eski hatalar; önce hatayı gösteren test yazıldı (`tests/test_v99_hatalar.py`), sonra düzeltildi.

| Hata | Düzeltme |
|---|---|
| **Sahte rekor:** işaretli set 100 → 50 kg düzeltilince rekor kalıyordu | Rekor tek kural (`prRefresh`): her değişiklikte yeniden hesaplanır, dokunma sırasına bağlı değildir. Saat çekirdeği de bunu kullanır. |
| **Şişen süre:** 52 dk'lık antrenman 4 saat sonra kaydedilince 240 dk | Son ✓'den 20 dk + ✓'li kardiyo dakikası sonra bitiş = son ✓ (`workoutEndTs`) |
| **Süperset arasına dinlenme:** önceki hareket yarımken | Sıra gruptan sorulur (`ssPick`) |
| **Yanlış günün hareketi silinir (nadir)** | Günü uygulama değiştirince o güne bağlı pencereler kapanır (`setDayIdx`): kilit ekranı, karta dokunma, gece yarısı |

## 9. Deneme

- **Codemagic (Mac'siz):** çekirdek testleri `swift test`; imzasız derleme; saat benzeticisinde örnek veriyle bütün ekranlar (2 dil, en küçük ve en büyük boy); telefon + saat çifti. Tahmini 150 dk/ay, ücretsiz sınır 250; ölçülmedi.
- **Benzeticide denenemeyenler:** `transferUserInfo`, telefonun uyanması, titreşim, gerçek nabız, bilek indirme, 32 bitlik saatler. Bunlar yayından sonra gerçek saatte (§10).
- Saat, son 50 günlük satırını (sağlık verisi olmadan) telefondaki tanılama günlüğüne yollar.

## 10. Yayından sonra sahibin deneyecekleri

1. Telefon yanında bir tam antrenman; sonra telefon uzaktayken bir tane. Set sayısı ve değerler.
2. Telefon kilitliyken ve AYK+ kapatılmışken set gönderme.
3. Dinlenme titreşimi: Sağlık izinli / izinsiz, bilek aşağıda; çift titreşim var mı.
4. Bitince Sağlık'ta tek antrenman ve doğru süre (20 dk'dan uzun ara verilip sürdürülen antrenman Sağlık'ta iki parça görünür; AYK+'da tek kalır).
5. Telefonda set ekleyip saatten devam etmek.
6. Çift dokunma ağırlık kavrarken yanlış algılanıyor mu.

## 11. Adımlar

Her adımın sonunda ilgili testler ve denetçi. **[ONAY]** olanlar ayrıca sorulur.

| # | İş | Bitti sayılır |
|---|---|---|
| 1 | **Görsel örnekler** (`temaci`): saat ekranları (küçük / büyük boy), kadran kısayolu, telefondaki "Saatten gelenler" kartı ve ayar satırı (iki tema) | Kullanıcı seçti |
| 2 | **Telefondaki dört hata** (§8) | Testleriyle düzeldi |
| 3 | **Çekirdeği ayırma** (davranış değişmez) | Kayıt JSON'u önce / sonra aynı |
| 4 | **Saatten gelenleri işleme** (JS), kalıcı kimlikler, "Saatten gelenler" kartı. **Kodlandı (24 Aralık)** | `tests/test_v99_saat.py`: aşağıdaki 28 senaryo, iki motor; `bozuk_veri.py`, `html_enjeksiyon.py` genişledi; `veri-bekcisi` baktı |
| 5 | **Swift çekirdek + telefon kutusu + `ios_proje.py`**. **Bitti (25 Aralık)** | `swift test` 23/23, imzasız derleme başarılı (Codemagic 7, 1 dk 51 sn) |
| 6 | **Saat ekranları**. **Bitti (25 Aralık, derleme 9)** | Benzetici görüntüleri; `ekran-denetcisi`, `iphone-denetcisi` |
| 7 | **Sağlık oturumu, nabız, titreşim**. **Bitti (25 Aralık, derleme 10)** | İzinli / izinsiz / kesilen oturum yolları |
| 8 | **Kadran kısayolu, çift dokunma, karttan saate geçiş**. **Bitti (25 Aralık, derleme 11)** | Derlendi, görüntülendi |
| 9 | **Son denetim. Bitti (25 Aralık, derleme 13); kullanıcının ekran ve metin onayı bekleniyor:** bütün testler, simülasyonlar, bütün denetçiler, metinler, gizlilik, mağaza görüntüsü | `yayin-denetcisi` "gönderilebilir" |
| 10 | **Yayın.** [ONAY: Apple kimlikleri ve profiller · `main` · yükleme · inceleme] | Yayında |

**Test listesi (4. adım):** eski kayıt değişmeden açılır · çekirdek öncesi / sonrası aynı kayıt · aynı istek iki kez · sırasız ve eksik paket · kayıt yazılamazsa onay yok · iki gün sonra doğru gün ve süre · aynı gün geç bitirme · sil / ekle yanlış sete yazmaz · bitmiş antrenmana geç set · başka gün sürerken ayrı kayıt · aynı set farklı kilo · açık menü ve yazılan kutu bozulmaz · bilerek 0 kg ve lb kayması · geri yükleme sonrası bekleyen istek · silinen antrenman geri gelmez · iki saat aynı `n` · gece yarısı ve saat dilimi · salt okunur ve kurulum · bozuk istek ve HTML · Sağlık verisi kayda girmez · iki yerde Kaydet tek kayıt · `finish` telefondaki ✓'yi düşürmez · geç gelen ✓ yeni kilo yüzünden kaybolmaz · yedekten dönünce kuyruk kilitlenmez · karttaki set `finish` ile ikinci kez yazılmaz · kart ve saat istekleri birlikte · yarısı saatte, yarısı telefonda tek kayıt · setler ulaşmadan telefonda başlatılan aynı gün birleşir.

## 12. Animasyonlar

**Saatte (kullanıcı istedi, 24 Aralık; oynayan örnek hazırlanıyor):** Tamamla'da ✓ ve dolan set çizgisi · dinlenme çubuğunun akıcı boşalması, son 10 sn'de sayının hafif atması · değişen rakamların yuvarlanması · yeni hareket adının aşağıdan gelmesi · özette sayarak artan sayılar ve bir kez beliren rekor yıldızı. Set yapılırken hiçbir şey kıpırdamaz (dikkat ve pil). "Hareketi Azalt" açıksa yalnız solma; hep açık ekranda animasyon yok. Animasyon hiçbir kaydı ve düğmeyi bekletmez.

**Telefonda (kodlandı, 24 Aralık):**

- **Kilit ekranı kartı ve ada:** set yazıları yuvarlanarak değişir, hareket adı aşağıdan gelir, karttan basılan set için "Dinlenme"nin yanında ✓ belirir. Yalnız sistemin izin verdiği geçişler; Swift henüz derlenmedi.
- **Sağlık satırı:** sayı sayarak artar. **Widget:** bilerek yok (sayı uygulama açıkken değişir, kimse görmez).

## 13. Doğrulanmayanlar

`transferUserInfo`'nun telefonu uyandırması (tasarım buna dayanmaz) · saatin bildirim iznini telefondan devralması (ikinci soru çıkarsa "izin bir kez sorulur" kararıyla çelişir, kullanıcıya sorulur) · plan paketinin boyut sınırı · titreşim için "Audio" kipinin incelemede sorun çıkarması (inceleme notuna gerekçesi yazılacak: Apple belgesi, antrenman oturumunda titreşim veren uygulamadan bunu istiyor) · Sağlık sorusunda Apple izninden önce kendi "Evet / Hayır"ımızın olması · geçmiş saatle bitirilen oturumun kabul edilmesi (20 dk boşta kalınca) · arka arkaya iki antrenmanın Sağlık'ta ayrı ve doğru görünmesi · kesilen oturumun kaydedilen kısmı · Sağlık toplamının çift saymadığı (belgeye göre saymaz, cihazda bakılacak) · süre ve dakika tahminleri.

## 14. Kaynaklar (24 Aralık 2026'da okundu)

Apple: [sendMessage](https://developer.apple.com/documentation/watchconnectivity/wcsession/sendmessage(_:replyhandler:errorhandler:)), [transferUserInfo](https://developer.apple.com/documentation/watchconnectivity/wcsession/transferuserinfo(_:)), [updateApplicationContext](https://developer.apple.com/documentation/watchconnectivity/wcsession/updateapplicationcontext(_:)), [antrenman oturumu](https://developer.apple.com/documentation/healthkit/running-workout-sessions), [Sağlık'ta silme kuralı](https://developer.apple.com/documentation/healthkit/hkhealthstore/deleteobjects(of:predicate:withcompletion:)), [Sağlık kayıtları ve kaynakları](https://developer.apple.com/documentation/healthkit/about-the-healthkit-framework), [Sağlık gizliliği](https://developer.apple.com/documentation/healthkit/protecting-user-privacy), [karttan saat uygulaması açma](https://developer.apple.com/documentation/activitykit/launching-your-app-from-a-live-activity), [Canlı Etkinlik ve animasyon](https://developer.apple.com/documentation/activitykit/displaying-live-data-with-live-activities), [güncel şartlar](https://developer.apple.com/news/upcoming-requirements/), [ekran görüntüsü ölçüleri](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications). Aynı anda tek oturum: [Apple forumu 819307](https://developer.apple.com/forums/thread/819307) (yalnız arama özetinden).
