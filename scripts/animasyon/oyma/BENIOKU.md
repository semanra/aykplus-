# Oyulmuş figür (kalça denemesi, 29 Aralık 2026)

Hedef görünüm 6 numara. Hazır model yok, indirme yok, ücret yok, şort yok. Veriler masaüstünde `AYK-animasyon-deneme/oyma` (depoda değil).

1. `fit.py` (Astra yazdı): eski gövdeyi 6 numaranın ön / yan / arka siluetine oturtur → `fit.npz` (ortalama fark ön 1,7 mm, yan 0,5 mm, arka 0,5 mm).
2. `oluk.py`: üç resimden yükseklik haritası (kas göbeği + sınır oluğu + ince lif, mm). Yan resimde kolun kapattığı yer elle verilir: `KOL` (alan), `CIZ` (kas sınırları), `LIF` (lif yönleri).
3. `ag.py` (Blender): gövdeyi 4 kez böler; dinlenme ve istenen duruş (`blender -b --factory-startup -P ag.py -- durus|- fit.npz gv4.npz ONEK 4 -.2 1.36 kare`).
4. `yansit.py din.npz h.npy`: haritayı yüzeye taşır. `yanbak.py [satır]` ön / yan / karışımı yan yana gösterir; dikiş ararken önce buna bak.
5. `ebe.py` (kemik sırası) + `tasi.py`: eski duruşları yeni eklem yerlerine taşır (`yer` = ayak sabit, `otur`). `et.py`: et hesabı (`../opus/et.py`'nin aynısı, kasık parçaları 33 mm yukarıda).
6. `uyarla.py`: duruşta sıkışan yerde oymayı alçaltır, yüzeyi yumuşatır.
7. `ciz.py`: mat gri çizim, zemin isteğe bağlı.

**Bilinen kusurlar:** çömelmede kalça kıvrımının yanında U biçimli sıkışma; bacağın iç yüzü ve ayak bileği içi düz (o yönden resim yok); uyluk yanında hafif enine iz; 90/90'da ayak yere tam değmiyor; parlama ve hareket henüz yok.

## Bütün figür, 6 numaranın 90/90 oturuşu (29 Aralık akşam)

1. `fit_ust.py`, `bas.py` (Astra yazdı): üst gövde, kol, el ve başı 6 numaranın siluetine oturtur → `fit2.npz`, `bas.npz`; bunlardan `govde2.npz` kurulur.
2. `kol_uzat.py 1.20 govde3.npz`: kol 6 numarada daha uzun; uzatma yalnız duruş ve et hesabında (kabartma eski ağda kalır).
3. `poz6.py govde3.npz p.npz 45,-36`: 6 numaranın ilk karesindeki kamera ve kemik dönüşleri. Kamera 10° yukarıdan; daha alçak alınırsa eller ve ayaklar yere oturmaz. Uyluk dönüşü yalnız kökte, diz sabit.
4. `et.py govde3.npz p.npz e.npz .018 7 1`, sonra `esle6.py e.npz p.npz y.npz nokta6.json .4`: resimdeki noktaları 6 numaradaki yerlerine çeker (ortalama fark 14,7 → 3,3 piksel; 1280 genişlikte).
5. `cizT.sh y.npz p.npz cikti.png 2560 0 -.45` çizer; `yy.py` yan yana koyar, `izgara.py` ölçü ızgarasıyla karşılaştırır.

**Dikkat:** `esle6.py` yalnız bu duruş ve bu kamera içindir; başka duruş için noktalar yeniden okunur. **Kusurlar:** arka ayak bileği buruşuk, kasıktaki kabarıklık 6 numaradakinden silik, sol uylukta terzi kası oluğu 6 numaradan aşağıda (yaklaşık 40 piksel), diz kapakları daha belirsiz.

## Parça parça oyma (29 Aralık gecesi)

1. `esle6.py e.npz p.npz z0.npz nokta6.json .4`; sonra iki tur `maske.sh z.npz p.npz` → `hat.py - hat.json` → `esle6.py z.npz p.npz z2.npz hat.json .25`: dış hattı 6 numaranınkine oturtur.
2. Eller: `el.py` (Astra) → `el.npz` (duruş + dinlenme) ve `tendon.py` (kabartma, mm). Gövdeye bilekten yumuşak geçişle takılır (`s0.npz`); tendonlar `B_h.npy`'ye eklenip `B_h_el.npy` olur.
3. `ISIK=6 bash ciz_s.sh s0.npz p12.npz cikti.png 2560 -.42` (yüzey değişmediyse `HIZLI=1`): `kare.py` kasları 6 numaranın karesinden okur (görünmeyen yer ayaktaki haritadan gelir) → `kutle.py` kütle ekler (elle çizilmiş alanlar) → `kaldir.py` ayağı en sonda yere oturtur → `ciz.py`.
4. `kes.py cikti.png`: göğüs, el, bacak, ayak yakın planları (k1–k4) ve s1.

Oyma köşelere yazılır (`uK_h.npy`), başka duruşta da kullanılır. **Kusurlar:** sağ yandan kalça kıvrımında yırtık gibi oluk; sol uyluğun kalçaya bağlandığı yerde fazla kıvrım; iki uyluk arasındaki arka kas eksik; arka ayak 6 numaradakinden yaklaşık 3 cm yukarıda; öndeki (sol) ayak yerden 38 mm havada; ayakta sol ve sağ bacak oyması aynı değil (kare iki bacağı farklı gösteriyor).

## İnce çizgi ve dolu gövde (30 Aralık, 34-37 numara)

30 numaraya 6,5 verildi: çizgiler kalın, doluluk ve ayrıntı az, görüntü kalitesi düşük duruyor. **Ölçülen neden:** gövde alanı 6 numarayla aynı (fark %1), kare de HD değil (1280x720; bizimki 2560). Fark tondaydı: en koyu %5 bizde 7, 6'da 50; çizgi kalınlığı (karaşapka 7/15/31) 13,4/22,0/30,9, 6'da 8,1/14,5/22,2. Şimdi 9,5/15,9/23,0.

1. `doku.py` (yaklaşık 2,5 dk): kareden 5120x2880 ayrıntı katmanı (`doku.png`: ton, lif, ince çizgi). Lif yönü, geniş gölge çıkarılmış ince dokudan okunur (yoksa lif gölgenin çevresini izler); karın blokları elle dikey.
2. `kare.py`: oluklar sığ (`OYMA`), yüzeyin karedeki yeri `uK_uv.npy`'ye yazılır; katman ağdan bağımsız keskin kalır ve köşeyle birlikte taşınır.
3. `duzle.py`: uyluk arasına kütle, kıvrıma yumuşatma. Derinlik onarımı (`DER`) kat kat deride yüzeyi yırttı, kullanılmıyor.
4. Son çizim: `FON=.018 KOYU=.07 DUNYA=.17 ANA=92 DOL=29 ALT=8 TON=1.0 LIF=.85 LIFK=.9 CIZGI=.8 HIZLI=1 ISIK=7 bash ciz_s.sh s0.npz p12.npz cikti.png 3200 -.56`. Ölçü `olc.py`, yakın plan `yak.py`.

**Kusurlar:** arka bacakta bilekle baldır arasında ayrıntısız gri yama ve ayak 3 cm yukarıda; ayak bileği bantları silik; diz kapağında kemik yerine lif var; uyluk arası boşluk 6'dakinden hâlâ biraz geniş; gölgeler 6'dakinden biraz koyu. Katman yalnız bu karenin gördüğü yüzeyde var; başka açılar denenmedi. Önceki sürüm: `yedek_tur30/`.

## Kütle, ton ve bütün açılar (30 Aralık öğlen, 38-43 numara)

İş bölümü: kas kütlesi Astra 6.3 (`kutle_a.py`), ışık-ton-çizgi-birleştirme Opus 5.6. Sonunda ikisi birbirinin en büyük 3 kusurunu yazdı ve düzeltti. **Ders:** önce düz gri (çizgisiz, boyasız) görüntüde kütle doğru olmalı; resmin koyuluğu derinlik değildir.

1. **Kütle:** `kutle_a.py` → `kutle_a.npy` (normal yönünde mm) ve `sil_a.npy` (bozuk oymayı silen maske). Kontrol: `KUTLE=1 bash ucisik.sh h.npy KLASOR onek` (düz gri, üç ışık).
2. **Ayrıntı katmanı:** `doku2.py resim maske cikti büyütme oran [x]` üç sınıf çizgi ayırır (ana sınır, iç ayrım, lif). Her görünüş için bir tane: `d6.png` (6'nın karesi), `don`, `darka`, `dyan`, `dyan2`. `yansit_uv.py` ayaktaki görünüşlerin yerini köşelere yazar.
3. **Birleştirme:** `bir.py kare|ayakta ONEK kutle_a.npy sil_a.npy` → `ONEK_h.npy`, `ONEK_katman.npz`. `kare` oturuş içindir (6'nın karesi, aynası, kalan yer ayaktaki görünüşler); `ayakta` yalnız ayaktaki görünüşler. Arka baldır 6'nın karesine nokta nokta oturtulur (`cift`); bu eşleme yalnız bu oturuş içindir.
4. **Yere oturtma:** `yere.py` → `v_otur.npz`.
5. **Çizim:** `. ./son_ayar.sh`, sonra `BOY=3200x1800 bash ab.sh ONEK KLASOR ad` (6'nın kamerası), `KATMAN=… bash acilar.sh h.npy KLASOR onek` (8 açı) ve `acisay.py`. Ölçü: `olc.py` (ton ve çizgi), `renk.py` (bölge rengi).

Ton: en koyu gölgeyi kaldırmak için bütün görüntüye eğri uygulamak arka planı da grileştirir; yerine figürün malzemesine küçük öz ışık (`OZ`) verilir. **Windows büyük-küçük harf ayırmaz:** `b_h.npy` yazmak `B_h.npy`'yi ezer; yeni önekler `v_…` olsun.

**Kusurlar:** oturuş ve ayakta için ayrı birleşim gerekiyor (hareketli videoda tek birleşim kurulmalı); ayak bileği bantları 6'dakinden silik; diz kapağı kemik gibi durmuyor; sol uyluğun içi yandan bakınca zayıf; arka ayak 6'dakinden yaklaşık 20 piksel yukarıda; en koyu gölge 6'dakinden biraz koyu.

## Kas ayrımı, yüz maskesi ve tek figür (30 Aralık öğleden sonra, 44-50 numara)

38 numaraya 7,7 verildi: "eksikler düzelsin, başarılı yerler bozulmasın". 38'in hâli `oyma/yedek_tur38/` içinde yazmaya kapalı; bu tur `oyma44/` kopyasında yapıldı.

1. **Kas ayrımı:** `ayrim.py d6.png d6b.png` (TONB=.95) yalnız bacaklarda: 6'nın açık-koyusu daha keskin ölçekte okunur (kaslar çizgiyle değil kenarındaki ton geçişiyle ayrılıyor), lif %35'e iner, ana sınırlar `sinir.txt`'deki noktalar arasında en koyu vadiyi izleyen kesintisiz ince yoldur. Bilek bandı ve diz kapağı ayrı ölçek alır. `ayrim_ayak.py` aynısını ayaktaki dört görünüşe uygular (`donb`, `darkab`, `dyanb`, `dyan2b`).
2. **Yüz:** `yuz.py` (Astra; `bas.py`'yi kullanır) maskeyi basamak gibi öne çıkarır, `panel.py` koyu yan paneli kulağa ve çeneye uzatır → `bas_poz3.npz`, `bas_ayak3.npz`. `cok.py` baş dosyasında `MAL`, `TON`, `PANEL` varsa kullanır.
3. **Kütle:** `kutle_b.py` (Astra): karın %20 dolgun, sol uyluk içi çukuru dolu, topuk çok az yuvarlak (arkadan hâlâ biçimsiz; Astra üyelik sınırına takılıp yarım bıraktı).
4. **Görülmeyen yer:** uyluk içini hiçbir kaynak resim görmüyor; `bir.py` orada sahte ayrıntı yerine düzgün yüzey bırakır (`ICU`).
5. **Tek figür (video için):** `AB=b D6=d6b.png python bir.py tek v_t kutle_b.npy sil_a.npy`: her yer ayaktaki görünüşlerden, bacak içi 6'nın karesinden, iki yan aynı. Aynı yüzey ayakta temiz, 90/90 oturuşunda gövde ve kollar bozulmuyor; zayıf yer geriye bükülen baldır. 47'deki ayakta resimler ve 49 bununla çizildi. **Hareketli deneme yapılmadı; önce kullanıcıya sorulur.**

Hepsini çizmek: `bash hepsi.sh` (büyük kareyle açıları aynı anda çizmek 16 GB belleği doldurdu; sırayla çiz), sonra `python teslim.py KLASOR`.

## Tek figür geliştirildi (30 Aralık akşamüstü, 51-57 numara)

44'e 8,3 verildi; 44 artık kalite hedefi ve `oyma/yedek_tur44/` içinde yazmaya kapalı (49'un sağındaki eski tek figür de orada). Bu tur `oyma50/` kopyasında yapıldı.

1. **Çizgiler yüzeyde:** bacaktaki ana kas sınırları, bilek bandı, çapraz kayışlar ve ayak sırtı kirişleri `yuzey_egri.py`'deki noktalardan `yuzey.py` ile ağın kendi yüzeyine işlenir; o bölgede resimden gelen çizgi ve oyma silinir. Böylece her duruşta aynı yerde kalır. Çizgi rengi köşede saklanırsa kesik kesik çıkar; bu yüzden **işaretli mesafe** (YD0-2) ve güç (YG0-2) saklanır, çizgiyi `cok.py` çizim anında hesaplar. Nokta seçmek: `tekbacak.py`, `bacakciz.sh`, `izgara.py`.
2. **Gövde:** `bir.py tek` kaburga ve karnı da 6'nın karesinden alır (`gv`); sınır göğüs kasının altında (`GUST` 1.425), daha aşağıda olursa en üst karın kası kırılır.
3. **Astra:** `maske4.py` (şakak genişledi, `bas_*4.npz`), `ara_*.py` (iki ara duruş, uzuv boyları aynı), `topuk_c.py` (`kutle_c.npy`).
4. **Kalan kusurlar:** ayakta arkadan topuk; ikinci ara duruşta diz arkası ve kasıkta sıkışma; öndeki bilek bandı 44'teki kadar kabarık değil; uyluk içi sade.

Hepsi: `bash hepsi50.sh`, sonra `python teslim50.py KLASOR`. **Hareketli deneme yapılmadı; kullanıcı resimleri görünce karar verecek.**

## İrilik seçenekleri (30 Aralık gecesi, 58-62 numara)

Kullanıcı figürü cılız buldu. `oyma60/` kopyasında `irilik.py B 1` ve `irilik.py C 2` ayaktaki ve oturan figürü irileştirir (`D_0_B/C.npz`, `v_otur_B/C.npz`); bel, baş, el, ayak ve boy aynı, çizgiler köşeye bağlı olduğu için değişmez. Çizim: `GRI=1 bash sec_ciz.sh A|B|C` (sırayla), sonra `python teslim_sec.py KLASOR`. Omuz genişliği 54,1 / 57,7 / 61,3 cm. 51-57'nin yedeği: `oyma/yedek_tur51`.

**Seçilen figürde temizlenecek:** omuz üstünde ince çizik (düz gride), dirsekte dikiş izi (C), C'nin omzu köşeli ve bacakları üst gövdeye göre ince. **Yarım bırakılan:** 90/90'ın orta anı, `poz_orta.py` (kemik + et hesabı bitti; gövde merkezi ~20 mm kayık, sıklaştırma ve yere oturtma kaldı); bitiş pozu = `v_otur`'un aynası. Uyluk çizgisi, bilek bandı, diz ve topuk işi Astra'da başlamıştı, durduruldu (`oyma-astra4/istek.txt`).

## Seçilen B figürü ve 90/90'ın üç pozu (30-31 Aralık gecesi, 63-68 numara)

Kullanıcı B'yi seçti. Çalışma kopyası `oyma60/`, bitmiş hâlin yedeği `oyma/yedek_B63` (yazmaya kapalı), seçim öncesi A/B/C `oyma/yedek_irilik`.

1. **İrileşme pürüzsüz:** `irilik2.py B 1`. Kaydırma denetim ağında hesaplanıp Catmull-Clark ile sıklaştırılır; omuz çizikleri ve dirsek izi yüzeyden kalktı. Eski `irilik.py` kullanılmaz.
2. **Pozlar:** `poz_orta.py govde3.npz p_orta.npz` + `et.py` (orta an, 6'nın klibinin 35. karesinden; kalça 129° bükülü) → `uret.sh bas` / `uret.sh orta` (`duz.py`: kaba et, el ve ayak yere; `irilik2.py`; `kivrim.py`: iç içe geçmeyi açar, kıvrımı gevşetir) → `bitis.py` (öbür yan = başlangıcın aynası). `ice.py` iç içe geçmeyi ve kaba et boşluğunu ölçer.
3. **Yüzey (Astra):** `yuzey_egri.py`, `yuzey.py`, `kutle_d.npy`: uyluk ayrımı, kabarık bilek bandı, diz, topuk.
4. Çizim: `gor.sh`, `acik.sh`, `hepsi60.sh 1|2`, sonra `teslim60.py KLASOR`. Blender'ı hep `blender_kilit.sh` ile çalıştır (aynı anda bir tane).

**Kalan kusurlar:** öndeki ayağın parmak ucu yerden ~1 cm yukarıda; orta anda uyluk ile karın kıvrımın içinde ~1,5 cm iç içe (dışarıdan görünmüyor); orta anda baş ~6 cm alçalıyor; diz ve kaval 44 kadar keskin değil; topuğun dış kenarı arkadan hafif köşeli. **Hareket yapılmadı.**

## Oturuş düzeltmeleri (31 Aralık gecesi, 69-75 numara)

Kullanıcı 63-68'de kalça, kasık, diz arkası ve topuğu sorunlu buldu (Orca oturumu iletti). Bitmiş hâlin yedeği `oyma/yedek_B69`, önceki hâl `oyma/yedek_B63`.

1. **İskelet birlikte çözülür:** `iskelet3.py` başlangıç ve orta anı aynı anda çözer; topuk iki pozda aynı noktada (fark en çok 1 cm), uyluk 409 ve kaval 549 mm her pozda aynı. **Bu yüzden başlangıç pozu 63-68'dekinden farklı:** leğen 32° dönük, iki ayak da önde. Eski duruşta arkadaki ayak geriye katlıydı, topuk üstünde dönerek orta ana geçemezdi.
2. **Et:** `et2.py` (zemin teması, `WC=2.5` hacim koruma) → `elyer.py` (iki pozda da kolu rahat bırakan ortak el yeri) → `duz3.py` (üst gövde, eller, baş) → `irilik2.py` → `kivrim.py` (kaba eti yassıltır ve yana yayar, kasık ve aşili gevşetir) → `bitis.py` (ayna). Hepsi: `python iskelet3.py && bash tam.sh && python bitis.py`; yalnız son aşama: `bash tam.sh son`.
3. **Yüzey:** kalça lifleri, orta kalça ve TFL sınırı, diz arkası kirişleri (Astra; kullanım sınırına takılıp yarım kaldı, güçlendirme ve topuk Opus). Ayaktaki gövde artık `D_0_T.npz` (`topuk_duz.py`).
4. Çizim: `gri.sh`, `yakin70.sh`, `hepsi70.sh 1|2|3`, sonra `teslim70.py KLASOR`.

**Kalan kusurlar:** orta anda kaba et yandan hâlâ dar (temas 29 × 9 cm); uyluk ile karın ve bükülü diz arkasında kıvrımın içinde ~12 mm iç içe geçme (`ice.py`: orta 16.548, başlangıç 4.386 nokta; 63'te 4.434 ve 804 idi, yani sayı arttı); orta anda aşil üstünde küçük çentik (bilek ~50° uzanıyor); arkadaki ayağın topuğu havada; kalça gövdeye göre sade. `ITME=8` iç içe geçmeyi azaltır ama kasığı buruşturur. **Hareket yapılmadı.**

## Kalça ve kasık, 63-68 temelinde (31 Aralık sabahı, 76-83 numara)

69-75 notu 7,2 ("geriye gitmiş"): duruşu değiştirmek ve lifleri azaltmak beğenilmedi. **Temel yine 63-68**; bu turda yalnız kalça, uyluk üstü ve kasık değişti, duruş ve bölge dışı 0,000 mm aynı. Çalışma kopyası `oyma76/` (Opus), `oyma-astra76/` (Astra); yedek `oyma/yedek_76`.

1. **Et çözümü (Opus):** `iskel.py` (kemik yerleri), `rehber.py` (kasık rehberi), `yogun.py` (6 mm deri ağı ve 9,5-12 mm kafes; bacak ayaktan başlayıp adım adım katlanır, zemin ve kendi kendine temas çözümün içindedir, `oturt()` kullanılmaz), `uygula.py` (yoğun ağa yayar, köşe numaraları aynı kalır), `bit76.py` (ayna). Ayarlar: başlangıç `AD=20 IC=8 BET=1 KB=120 WS=.3 KBT=.4 KK=4 YUV=sol YB=.6 YK=3 REHF=y/rB1.npz IN=.028 BUY=".075,.07,.93,.07,1.55;.13,.05,.92,.055,1.75;.10,.05,.86,.05,1.25"` ile `yogun.py bas y/b11.npz .012 40`; orta `AD=20 IC=8 BET=1 WS=.6 KB=55 PUB=1 KBT=.3 KK=3 REHF=y/rA3.npz REH="60,.035,.03,.86,1.25" BUY=".08,.075,.93,.07,1.55;.10,-.09,1.0,.06,.6"` ile `yogun.py orta y/o21.npz .0095 40`.
2. **Son şekil (Astra):** `sekil.py` → `sekil2.py` → `sekil3.py` (y/op_* → a_* → a2_* → a3_orta). Seçilen Astra hâli: `a2_bas` + `a3_orta` + başlangıcın aynası. Üçüncü tur kullanım sınırında kesildi; kayıtlı hâli denetlendi ve betikten birebir üretiliyor.
3. **Denetim:** `denetim.py bas|orta|bit dosya…` (gerilme, sıkışma, iç içe geçme, zemine batma, temas, bölge dışı fark). Görünüşler `bak.sh` / `k.sh`, teslim `hepsi76.sh` + `teslim76.py`, kör karşılaştırma sayfaları `kor.py`.
4. **Sonuç (Eski / Opus / Astra):** temas başlangıçta 240 / 327 / 354 cm², ortada 172 / 176 / 240; iç içe nokta 122 / 24 / 0 ve 879 / 687 / 659. Kör yapay zekâ puanı başlangıç 5,5 / 4,5-5 / 7, orta 4-4,5 / 6-6,5 / 7. Kötüleşen: deri gerilmesi başlangıçta %45 → %92.

**Dersler:** başlangıçta leğen kemiği 4-5 cm yüksek kurulmuş, "iki torba" bundan (84 turunda ölçüldü: et çözümü kemiği zaten indirmişti, yüksek kalan gövde, ~2,5 cm); et sonradan aşağı çekilmez, leğen `IN` ile indirilir. Sol kalça dibindeki çukur üç denemede de (büyüme, ince levha dolgu, kabuk dolgu) kodla kapanmadı, elle şekil kapattı. Sayı iyi olunca resim iyi olmuyor: Opus'un başlangıcı sayıda iyi, kör gözde eskiden kötüydü. 63-68'in ortası eldeki `kivrim.py` ile 0,68 mm'ye kadar farklı üretiliyor; temel olarak kayıtlı dosya alınır.

**Kalan kusurlar:** baştan ayağa liste `eksikler.md`; gerçek oturuş notları `kalca-notlar.md`. **Hareket yapılmadı.**

## Ayak, leğen denemesi, kasık/yan kıvrım, iki çizgi (31 Aralık, 84-92 numara)

Kullanıcı Astra'nın kalçasını seçti (temel = `oyma76/astra2/as_*`). Çalışma kopyası `oyma84/` (Opus) ve `oyma-astra84/` (Astra), yedek `oyma/yedek_84once`. Köşe sayısı ve numaraları aynı.

1. **Ayak (Astra):** `ayak_sekil.py` → `ayak_sekil2.py` (ayakta, sol ayak yazılır, `ayakyaz.py` aynalar). Topuk eğimi 18° → 5°, topuk eni 9,2 → 7,2 cm, iç kemer açık, boy 29,7 cm aynı. Bakmak: `ayakbak.sh`, gerçek iç yüz `ic.sh`, sayılar `ayakolc.py`.
2. **Oturuşa taşıma (Opus):** `python ayak_tasi.py y/ay2.npz T0_bas.npz Y_bas.npz y/ay1.npz` (yük taşımayan topuk yuvarlak kalır) ve `python ayak_tasi.py y/ay2.npz y/B_a4_orta.npz Y_orta.npz - 14` (aşil dibindeki çentik gevşetilir). Ayak bileğin, kaval dizin çevresinde döndürülüp yere oturtulur; z .66 üstü 0,0 mm aynı. Öbür yan `ayna84.py`.
3. **Leğen denemesi (Opus, ayrı kopya, kullanıcı seçecek):** `OM=9 python legen.py 30 6 y/L30.npz y/L30_bas.npz .6`: gövde 30 mm, leğen 6 mm aşağı; el, ayak, diz 0 mm; dirsekler 175 → 151°. 32 mm ve üstü uylukta yama, 50 mm kaba ette keskin kenar yaptı.
4. **Dizler yukarıda (Astra):** `sekil4.py`; yan kıvrımın parlak kancası gitti. Kasığın iki köşesindeki koyu çukur üç denemede de çözülmedi, eski hâli kaldı.
5. **Çizgi (Astra):** `cizgi84.py` + `yuzey84.py`: sağ kalça halkaları (sıkışmış deri değil, liflerin uyluk çıkıntısında tek noktaya toplanması) seyreltildi; topuk altındaki yay izi silindi.
6. **Teslim:** `hepsi84.sh`, `ic.sh`, `teslim84.py`; yarım kalan çizimi `eksik84.py` küçük parçalarla sürdürür (bellek 5 GB altındaysa bekler; bir çizim ~2,7 GB ister). Bitmiş hâlin yedeği `oyma/yedek_84`. **Hareket yapılmadı.**

**Ders:** Blender kilidi adil değil; uzun toplu çizim Astra'yı bekletir, büyük çizim Astra boştayken yapılır.

**Kalan:** kasık köşeleri (üç deneme), yan kıvrımın üst gölgesi, topuk yastığının kenarı düz gride belli, önden iç bilekte iki hafif çıkıntı, ayak boyu %17,3 (ortalama ~%15). Kullanıcı 88'de seçecek: şimdiki / indirilmiş.

## Birinci düzeltme turu (31 Aralık akşamı, 93-100 numara)

Altı işlik liste Orca oturumundan geldi. Çalışma kopyası `oyma93/` (Opus) ve `oyma-astra93/` (Astra), bitmiş hâl `oyma/yedek_93`. Başlangıç işleri yalnız **indirilmiş** kopyada yapıldı; "şimdiki" (`oyma/yedek_84/Y_bas.npz`) bayt bayt aynı.

1. **Ayak (Astra):** `ayak_sekil3.py` (ay2 → ay3): topuk yastığının basamağı gitti, iç bilekte tek çıkıntı, dış oluk sığ. En 7,2 cm, boy 29,7 cm aynı.
2. **Ayakta kasık arası (Astra + Opus):** `python kasik_ayakta.py --kemer` (ay3 → ay4_kemer), `python kemer_gecis.py y/ay4_kemer.npz y/ay4.npz 850`. Tavan z .964'te; ilk iki deneme sınır .92'de olduğu için boşa gitti.
3. **Başlangıç kalçası (Astra):** `kalca93.py` (L30b → h_son): yere değen alan 354 → 421 cm², alt aralık 36 → 18 mm. Bedel: ortalama gerilme %90 → %102.
4. **Bel:** `belton.py` (arkadaki ton basamağı), `belkivrim.py GİRDİ ÇIKTI 14` (aynı yerdeki gerçek kırık, 2,7 mm), `cizgi93.py` (Astra: yandaki dikey kesik ve sağ kalçaya altı ince lif), `lifbit.py` (lifleri öbür yana aynalar). Sıra: *2_ → *3_ → *4_ yüzeyleri.
5. **Dizler yukarıda kasık (Opus):** `ayir.py` (iç içe geçeni yalnız orada ayırır, 0 tur yumuşatma) → `katuc.py y/g0.npz y/orta6.npz 35 -15.4 11.7 7` (kıvrımın alt ucunda eğrilik akışı). İç içe nokta 658 → 268.
6. **Oturuşa taşıma:** `PAR=30 PARG=1.5 python ayak_tasi.py y/ay3.npz y/h_son.npz N_bas.npz y/ay1.npz` (öndeki parmaklar 40 → 32 mm), `python ayak_tasi.py y/ay3.npz y/orta6.npz N_orta.npz - 14`, öbür yan `ayna84.py`.
7. **Teslim:** `YZ=4 python ciz93.py 590 zayG …` (eksik olanı küçük parçalarla çizer) + `teslim93.py KLASOR`. **Hareket yapılmadı.**

**Dersler:** Astra'ya verilen bölge sınırı önce ölçülür. İnce levha (`biharmonik`) dinlenme ağının komşuluğuyla kurulunca sıkışmış kıvrımı düzgün sanıyor; pozdaki gerçek uzunlukla (kotanjant) kurulan akış işe yaradı.

**Kalan:** dizler yukarıda kasık çukurları yumuşak ama görünür (iki deneme doldu, kıvrımın içi biraz daha sıkışık); sağ kalça yanındaki bulanık yer hâlâ seçiliyor. Kullanıcının puanı ve 88'deki seçimi (şimdiki / indirilmiş) bekleniyor; "şimdiki" seçilirse 1, 3, 4 ve 6 o kopyaya da taşınır.

## İkinci (son) düzeltme turu (31 Aralık gecesi, 101-110 numara)

Çalışma kopyası `oyma101/` (Opus) ve `oyma-astra101/` (Astra), bitmiş hâl `oyma/yedek_101`. "Şimdiki" yine bayt bayt aynı.

1. **Eller (Opus):** `el_bas.py` destek ellerini dinlenme elinden yeniden kurar: düz avuç, parmak eklemleri tek tek yere, bilek yay gibi bükülür, kol iki kemikli ters kinematikle yetişir, dönme ön kola yayılır. Başlangıç `DIRSEK=168 DIRR=-45 DIRL=22 python el_bas.py P0_bas.npz ÇIKTI .352,.108 -.355,.055 45 118`; dizler yukarıda `DIRSEK=168 python el_bas.py P0_orta.npz ÇIKTI .385,.14 -.385,.14`; öbür yan `ayna84.py`. Ölçüm `elolc.py`, kol-gövde çakışması `koltuk.py`, bakmak `elbak.sh`.
2. **Çizgi ve diz (Astra; dizin yuvarlak köşesi Opus):** `cizgi101.py` (uyluk içi, baldır altı, diz yüzeyi; *4_ → *5_ yüzeyleri, w4_s → w5_s), sonra `diz101.py` (Q0_* → Y_*, en çok 3,9 mm; oturuşlarda gücü .78 / .82). Bakmak `balbak.sh`, `dizbak.sh`.
3. **Teslim:** `python ciz101.py 590 zbasG …` + `teslim101.py KLASOR`. **Hareket yapılmadı.**

**Dersler:** iki elin çizgisi "farklı" sanılıyordu; veri eşti, eller farklı dönüktü (önce yüzeyi ayna ile ölç). Omuz sabitken avuç ancak gövdeye yaklaşınca yere yetişir.

**Kalan:** oturuşta kollar ayaktakinden %10-12 uzun (eski turlardan; omuz inmeden düzelmez), bükülü dizde kapak hafif, kasık çukurları (dizler yukarıda). Kullanıcının puanı ve 88'deki seçimi bekleniyor.

## Kol boyu, kas etiketi ve ilk ışık (1 Ocak 2027 gecesi, 111-127 numara)

Çalışma kopyaları `oyma111/`, `etiket/`, `isik90/`, `squat/` (Opus) ve `oyma-astra111/`, `etiket-astra/`, `squat-astra/` (Astra). Bitmiş hâller `oyma/yedek_111`, `yedek_etiket`, `yedek_isik`, `yedek_squat`. "Şimdiki" ve `yedek_101` bayt bayt aynı.

1. **Kol boyu (`yasla.py`, `poz111.sh 4`, `omuz111.py`, `bitisle.py`):** oturuşta uzamış kol atılır, ayaktaki kol yeniden takılır. Fark omuzun inmesi, gövdenin geriye yatması ve hafif kamburlukla kapanır; avuçlar yerde kalır. Omuz ve koltuk altını Astra yonttu. Üst kol ve ön kol ayaktakinin %2'si içinde (önce %10-12 uzun). Teslim `ciz111.py` + `teslim111.py`.
2. **Kas etiketi (`etiket/`):** `tohum.py` (33 kasın tohum çizgileri, uygulama grubu, renk) → `etiketle.py` (figürün koyu çizgilerini duvar sayan yüzey uzaklığı) → `etiket.npz` (`no` 0-33, `yan` ±1). Denetim `ebak.py`. Etiket köşeye bağlı olduğu için bütün duruşlarda geçerli. Üst trapez (33) düz bir kesimle ayrılır, çizimde sınırı yok.
3. **Işık (`isik/`):** `siddet.py` duruşa göre kas şiddetini yazar (kenar yalnız içe yumuşar, komşuya taşmaz) → `ciz9.sh` aynı kamerayla gri resmi ve maskeyi çizer (`renkcek.py`) → `isik9.py` rengi figürün kendi aydınlığından geçirir, çizgiler okunur. Mor = esneyen, turkuaz = çalışan. Harita `hrenk.py` + `harita.py`, sayfalar `teslim_isik.py HEDEF c|d`.
4. **Squat altı (`squat/`):** `squat_kur.py` (iskelet: uyluk yatay, diz 114°, kaval 26°, kollar önde) → `yogun.py squat y/s1.npz .012 60` (`AD=20 IC=8 BET=1 WS=.5 KB=55 PUB=1`; kalça eti, zeminsiz) → `uygula_s.py` → `squat_yont.py` (Astra). İç içe nokta 1146 → 0.

**Dersler:** ilk ön uyluk etiketi yanlıştı (rectus femoris iki parça çıkmıştı, büyük oval vastus lateralis sanılmıştı); etiket önce anatomiye göre okunmalı, kasın tek parça olması yetmez. Kaynaklar 90/90'da arkadaki bacak için anlaşamıyor, bu yüzden orası çok hafif yanıyor.

**Kalan:** `eksikler.md`, "111 turu". Hareket ve video yapılmadı; kullanıcının puanı ve 88'deki seçimi bekleniyor.

## Yeni oran, barlı squat, gerçek 90/90 yolu ve ilk video (1 Ocak 2027, 128 ve sonrası)

Betikler `yeni/` içinde, çalışma kopyası `AYK-animasyon-deneme/yeni/` (Opus) ve `yeni-astra/` (Astra). Temel "İndirilmiş". Bu turda yöntem değişti: poz artık tek tek yontulmuyor, bütün vücut gerçek hareket yolu boyunca **tek et çözümüyle** bükülüyor; aşamalar ve video kareleri aynı yolun noktaları.

1. **Oran (`oran.py`, `olcu.py`):** kaval 11 cm kısa, üst kol 6 cm ve ön kol 1,5 cm uzun, ayak %11 ve el %5 küçük; boy 173,8 cm. Ölçü kaynağı Drillis-Contini. Baldırı Astra yeniden biçimlendirdi.
2. **İskelet (`kemikler.py`):** duruş sözlüğü → her kemiğin katı hareketi; bacak ve kol iki kemikli ters çözüm. `squat_d.py` (u: 0 ayakta, 1 alt), `otur_d.py` (f: -1 sol bacak önde, 0 dizler yukarıda, +1 sağ önde), `eller.py` (barı kavrayan / yere basan el), `taban.npz` (avuç, taban ve topuk noktaları: her pozda zemine tam değer, topuk yerinde döner).
3. **Et çözümü (`kafes.py` → `beden.py`, sürücüler `squat_c.py`, `otur_c.py`):** 12 mm kafes, hacim korunur, deri eğilmeye direnir, kendine, zemine ve bara değer. Yarım tur 13-16 dakika. `DEVAM=` kayıttan sürdürür, `ARA=` adım başına tekrar, `YON=1` öbür yan. Kaba deneme için `kafes_k.npz`.
4. **Tam ağ (`yogunla.py`, toplu `kareler.py`):** sonuç 2,4 milyon köşeye yayılır, ince biçim yerel dönüşle taşınır.
5. **Lif çizgileri (Astra: `lif_alan.py`, `lif_poz.py`, `cok.py` içindeki `LIFN` / `LIFS`):** her kasta lif yönüne giden demet ve ince lif. Bulanıklığın sebebi buradaydı: eski lif resmi uyluk, diz ve yan kalçada zaten soluktu, gerilince büsbütün siliniyordu. Çizgiler köşeye bağlı, kayamaz; gerilen yerde araya yenisi belirir.
6. **Işık (`siddet.py`, `isik10.py`, `maskeler.py`):** boşluklar en yakın kasa katıldı; hacim ve dışa taşan hale eklendi. Güç aşamaya göre değişir.
7. **Resim:** `hizli.py` (saniyelik gri önizleme), `ciz.sh`, `asama.py` + `film.sh` + `sayfa5.py` (beş aşama), `aciciz.py` (resme açı yazar), `bar.py` (`GIZLE=1` yakın diski saklar).
8. **Video:** `duzelt.py` (uzun çözülen karenin farkını komşulara yayar) → `zaman.py` (yavaş başlayıp yavaş biten zaman eğrisi, gerçek 3B ara kare) → `film.sh` (tek Blender oturumu, iki kamera) → `filmyap.py` (ışık + H.264). Ölçüm `olc_film.py`: el ve ayak kayması, kemik boyu, sıçrama, lif değişimi.

**Dersler:** ayağı bilekten döndürmek topuğu 10 cm gezdiriyordu, gözle fark edilmedi, ölçüm yakaladı. Topuktan döndürünce 5-6 cm'ye indi; iskeletteki dönme noktasının sabit olması yetmez, kayma yere değen deriden ölçülür (`kayma.py`). Aşama karesini komşusundan uzun çözmek videoda sıçrama yapar. Yan kalçadaki çukur, oradaki deriyi eğilmeye daha dirençli yapınca kapandı. Blender'a çıktı yolu hep tam yol verilir, yoksa `C:\\` köküne yazar.

**Turkuaz kademeleri (1 Ocak 2027, 136-142):** `isik10.py` içinde `KAD`; `KADEME=3 python filmyap.py squat CIKTI.mp4`. 0 = 133'teki hâl, 3 = bir kademe parlak (önerilen), 4 = iki kademe parlak; 1 ve 2 sakin kademelerdi, iptal (kullanıcı daha ÇOK parlama istiyor). Mor etkilenmez. Karşılaştırma `sayfa136.py HEDEF 0,3,4`, yakın plan `yakin.py`, ölçüm `tur_olc.py`, `ana_yar.py`, `vid_olc.py`. Blender'da yeniden çizim gerekmez.

**Eksikler ve netlik (2 Ocak 2027, 143-148):** `KADEME=3` artık varsayılan (`isik10.py`, `filmyap.py`). Büyük boy: `zaman.py y/v7/is.json y/film_o2 60 1200x1040 180:15:4.1:.37`, squat `y/film_s2` (1200x1360); `isik()`'e `ol=genişlik/600` verilir, yoksa çizgi süzgeci büyük karede yanlış ölçekte kalır. `parca.sh is.json SON KAÇ` işi parça parça çizer (`ENCOK`), arada kilidi bırakır. Süre: squat kare başına 45 sn, 90/90 75 sn. ÇALIŞIRKEN `film.sh` / `film_b.py` DEĞİŞTİRİLMEZ (bash dosyayı parça parça okur).
- `sekil_alt.py` (Astra; `sekil_alt.npz` depoda yok, `AYK-animasyon-deneme/oyma/yedek_143`): squat'ın altında (u > .45) kalça, diz üstü ve lif yönü düzeltmesi. `SEKIL=1` ile film hattında açılır. Diz alanı sonradan daraltıldı (npz içindeki `sil`, `hp`, `ds`), yoksa kas sınırları yarıda kesiliyordu; `SEKIL_GEC=1.5` iki lif yönünün üst üste binmesini önler. `python sekil_alt.py kur` bu daraltmayı GERİ GETİRMEZ.
- `siddet.py`: kasık söndürmesi z .955'te biter (gri yama buradan geliyordu). `maskeler.py` yeniden çalıştırıldı.
- `ayaksim.py`, `ayakyol.npz` (c=.85, dy=-.003): 90/90'da topuğun yuvarlanma yolu, `otur_d.py` okur. Çözüm `y/o7n`, `y/o7p`; gövdeler `y/f7n`, `y/f7p`, `y/g7`. Yerdeki kayma 135 mm → 43 mm.
- `once_sonra.py`, `netlik.py`: karşılaştırma sayfaları. `sil_liste.py`: temizlik listelerini yazar, silmez.

## Üretim planı ve hız ölçümleri (2 Ocak 2027)

Plan: `PLAN_URETIM.txt` (bu klasörde; kullanıcı kararı bekliyor, yeni hareket çizilmedi).
- **Cycles bu bilgisayarda İŞLEMCİDE çalışıyor:** sürücü 457.49, Cycles CUDA için en az 580 ister ve sessizce işlemciye döner. `cok.py` artık `AYGIT:` satırıyla yazar.
- **EEVEE çalışıyor:** `sure_olc.py` `DENEY=8` bütün filmi çizer (kare 9 sn, Cycles 42-45 sn). EEVEE 38 ayrı nitelik okuyamaz (gövde pembe çıkar); tek değerli olanlar dörderli renk kanallarına paketlenir. Betikte bar konumu kare başına verilmeli.
- **Hızlı Cycles:** 6 örnek + dar kadraj + maske aynı çizimde (`DENEY=5`), kare 15 sn.
- **Düzeltme şekli:** `duzeltme_sekli.py`; aynı harekette 5 çözülmüş poz arası karıştırma ortalama 0,3-0,4 mm, en kötü 25-28 mm; başka harekete taşınmaz.
- **Boyut:** `mp4_d.py` (H264 / H265, CRF, genişlik). 900 piksel HEVC CRF 26 = 0,34 MB.
- **Arka plan örneği:** `tema149.py`, uygulamanın gerçek hareket sayfasında.

## 30 örnek hareket (2 Ocak 2027, sürüyor)

Betikler `yeni/`, pozlar `yeni/h/hNO.py` (NO = uygulamadaki çizim numarası). Yol: poz → önizleme → sıçrama ölçümü → et çözümü → film → ölçüm → iki zeminde teslim.

1. **Poz (`poz.py`, `h/`):** her hareketin `poz(u)` işlevi elle yazıldı (ayak yeri ve açısı, kalça, omurga, kollar, tutuş). `ayak` / `basan` tabanı yere basar, `kavrat` eli alete oturtur (bilek en az bükülecek dönüşü arar), `kavrat_db` serbest dambılda sapı ön kola dik tutar, `cekis` deadlift'te barı her fazda bacağa 1,5 mm yakın götürür.
2. **Önizleme ve denetim:** `onizle_cok.sh NO..`, `birlik.py`, `say.py`. **`sicrama.py NO,NO`** kareler arası sıçramayı ölçer (film çizilmeden önce zorunlu; sabit karelerde görünmeyen 68 mm'lik diz atlamasını bu buldu). `bosluk.py` barın gövdeye uzaklığı.
3. **Et:** `coz.py` beş pozu çözer, `yay.py` yoğun gövdeye yayar; fark `kukla.py` ile yerel eksende karıştırılır, küçük poz düzeltmesi yeniden çözüm istemez. `kuyruk.sh "NO:0,.25,.5,.75,1"`.
4. **Film:** `film_kur.py` (otomatik kadraj, baş dahil), `film_k.sh` (EEVEE, saydam), `olc_film.py`, `teslim.py` (`zemin.py` ile koyu ve açık). Hepsi sırayla: `hat.sh NO..`. Karşılaştırma `grup.py N NO..`, rapor `rapor.py`.
5. **El:** tutuş `el_gecis.py` (Astra'nın `kavra3`'ü), yere basan el `el_yer.py` → `el_duz.npz` (başparmak avuç düzleminde, avuç dibi ve parmak uçları birlikte yerde), öbürleri `el_bicim.py`.

**Dersler:** (a) Kol 180 dereceye yakın dönünce dördey işareti atlıyordu, `kukla.py` işareti üst kemiğe göre seçer. (b) Kol ya da bacak tam düzken ters çözüm tekildir: dirsek 8-14 derece bükük bitir. (c) Ölçülen uzaklık işaretsizse alet etin içinde olsa da küçük görünür. (d) Baş ayrı nesnedir, kadraja ayrıca katılmalı. (e) Video paketleme aynı Blender kilidini bekler; kilit kısa işe öncelik verir.
