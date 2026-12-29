# Opus 5.6 figür yöntemi (26 Aralık 2026)

Model ve iskelet: `AYK-animasyon-deneme/3d-figur/ayk.blend` (masaüstü, depoda değil). Yenilik: deri kemiğe doğrudan bağlanmaz. Vücudun içi 18 mm hücrelerle doldurulur, kemik çevresi sert, doku yumuşak ve hacmini korur (`et.py`, projective dynamics). Uyluk–baldır, karın–uyluk ve yer teması hesaba katılır.

Bütün ara dosyalar tek çalışma klasöründe durur; betikler oradan çalıştırılır. B = `blender -b ayk.blend -P`.

1. `B aktar.py -- govde.npz` (ağ, ağırlık, iskelet) · `B doku_al.py -- KLASÖR` sonra `python dikis2.py` (uyluktaki dikişi onarır, `tz_*.npy`).
2. Duruşlar: `B poz_squat.py -- poz_squat.npz` veya `python poz_doksan.py govde.npz poz_d+.npz 1` (ve `poz_d-.npz -1`). Oturuşta kalça yüksekliği: kaba hesap + `olc_d.py et_t.npz poz_t.npz yaz` → `hz.npz`.
3. Et: `python et.py govde.npz poz.npz et.npz .018 12 [zemin]` (1–2 dk).
4. Ara kareler: `ara.py` (squat) / `ara_d.py 48 a dk.npz` (90/90; `a` = hafif kasık yumuşatması). Hızlı bakış: `on.py` (işlemciyle, saniyeler).
5. Çizim: `B ciz.py -- KLASÖR/x.npz KLASÖR/x.npz ÖNEK 0,1,2 açı:yükseklik:uzaklık:hedef 900 56` (tam yol ver). `MOR=1` = mobilite rengi, `AYGIT=CPU` = işlemci. Kare başına 13–18 sn.
6. `film.py önek açı kare_sayısı çıktı.mp4 dipte_bekle üstte_bekle` (ileri + geri döngü, 30 fps).

Yeni hareket = yeni duruş betiği; `poz_doksan.py` içindeki iki kemik çözümü ve el / ayak yere basma ölçümü yeniden kullanılır. Bitmeden bak: `olc_d.py` ile kalça, el, ayak yerden kaç mm.

## 2. tur (26 Aralık): anatomi ve yüzey

Eski kabartma dokuları (`tx_*`, `tz_*`) kullanılmaz. Gövde, kol ve ayak çizimi Gemini'nin üç görünüşünden (`gemini-anatomy/heykel-apose-on|yan|arka.jpg`) gelir. Uyluk, kalça, baldır ve gövde yanı elle tanımlı kas sınırlarıyla çizilir, çünkü yan resimde el bu bölgeyi kapatıyor.

1. `python govde2.py -.042 .998 .098 .020 gv4.npz .578`: kalça ve diz eklemi insandaki yerine alınır, popoya hacim eklenir (kalça y, z, x; hacim m; diz z).
2. `python boya.py gv4.npz 2048` → `tb.npy`, `tb_p.npz`.
3. `bash doku.sh` → `tb2.npy` (renk, birincil kas, ikincil kas, kabarıklık). Kaslar `kas_ciz.py` içindeki `K` tablosunda: (yükseklik, sol açı, sağ açı); 0 ön, 90 dış, 180 arka, 270 iç. `g=(birincil, ikincil)` renk gücüdür: başka hareket için yalnız bunlar değişir (üst gövde kasları henüz tabloda yok).
4. `B poz_squat3.py -- gv4.npz 9 38 87 30 12 pz6.npz` (kare, gövde eğimi, uyluk, kaval, bel payı) → `python et.py gv4.npz pz6.npz e6.npz .018 7` → `python duzelt.py e6.npz e9d.npz` (uyluk altı, popo altı geçişi, diz kapağı) → `ara.py`.
5. `bash uc.sh ar9.npz ar9.npz ÖNEK kareler açılar 800 14` (ÖNEK içinde klasör olmaz; video için başına `SEV=2`; 80 kare yaklaşık 8 dk; `ciz3.py` + `gorunum3.py`), sonra `python hale.py 0|1 kareler` (ışık halkası; 1 = mor), en son `film.py`.

Puanlar (kör, bağımsız denetçiler): ilk hâl 4,8 ve kullanıcıdan 3,5; 2. tur ortası görsel 6,4, antrenman 7. Kullanıcı görmeden "tamam" sayılmaz.

## 3. tur (26 Aralık gecesi): "boya ve yansıt" — geçerli yöntem

Derinin rengi artık elle çizilmez. Figür standart duruşta düz (ortografik) çizilir, Gemini (Neon) yalnız yüzeyi uygulama resimlerinin mürekkep tarzında yeniden boyar, sonuç aynı açıdan geri yansıtılır. 2. turun `boya.py`, `doku.sh`, `gorunum3.py`, `hale.py` dosyaları yalnız eski sürüm içindir. Ara dosyalar ve boyamalar (`gem/`) masaüstünde: `AYK-animasyon-deneme/opus/`.

**Bir kez yapılır (deri boyaması, bütün hareketlerde ortak):**
1. `python kanon.py` (standart duruş) → `python son_duzelt.py kanon.npz kanon.npz` (boyun, parmak) → `B ince_ag.py` → `python harita2.py`. `boyun_uv.py` boyna dokuda ayrı yer açar (asıl açılımda iki yarı üst üsteydi).
2. `bash gor.sh ÖNEK "ad:açı:kısım:cx:cz:boy,…"` ile resim çiz → Gemini'ye "yalnız yüzeyi boya, dış çizgi birebir kalsın" → `birles.py` (ekran görüntüsünden birleştirme) → `al2.py` (dış çizgiye oturtma; resmin sol köşeleri gri değilse kullanma, ham resmi al).
3. `bash giy.sh` bütün boyamaları `td.npy` dokusuna işler; `python kabar.py` çizgilerden kas kabarıklığı çıkarır; `kasla.py` renk kodlu haritadan kas maskesi (`kas.npy`) üretir. Kafa ayrı parçadır: `bas_yan.png` + `bas_doku.py`, biçimi `bas_kalip.py`.

**Her hareket için:**
1. Duruş (`poz_squat3.py` → `pz8.npz`; ayarlar `gv4.npz 9 30 87 36 11`) → `et.py` → `duzelt.py` → `ara.py` → `son_duzelt.py`.
2. `SEV=2 bash bes.sh ar.npz ar.npz ÖNEK kareler açı:yükseklik:uzaklık:hedef,… 1000 14` → her kare için üç dosya: resim, kas maskesi (`_a`), derinlik (`_d`). Görüntü başına yaklaşık 9 sn.
3. `python nabiz.py ÖNEK AÇI çıktı.mp4 [mor]` → kontur, parlama ve yanıp sönme. Parlama ayrı katman olduğu için yeniden çizim gerekmez (`isik.py`, güç 0–1).
4. Çalışan kaslar `giydir.py` içindeki `maske(O, ana, yar)` ile seçilir: 0 ön uyluk, 1 büyük kalça, 2 yan kalça, 3 arka uyluk, 4 iç uyluk, 5 baldır. Kol ve gövde kaslarının haritası henüz yok.

### 3. turun ikinci yarısı (26 Aralık sabahı)
- **Duruş (`poz_squat3.py … 9 33 87 33 11 pz11.npz`):** gövde 33°, uyluk 87°, kaval 33°. Ayaktayken bacaklar dik, ayak arası geniş, bilekler düz, başparmak işaret parmağı yönünde. Ağırlık merkezi dipte ayak ortasında (y −0,099; ayak −0,227…0,055).
- **`son_duzelt.py girdi çıktı duruş.npz`:** duruş verilirse boyun 17 mm kısalır (kafa `BK` ile birlikte iner), baldır 7,5 mm dolgunlaşır. Ana modele (kanon) uygulanmaz, yoksa boyalar kayar.
- **Bükülü duruştan boyama:** diz (`dz*`) ve dirsek (`ek*`) dipteki duruşta çizilip boyatılır, `ince_p13/14.npz` (aynı ağın bükülü hâli) ile aynı dokuya geri yansıtılır. Düz duruşta boyanan diz bükülünce kıvrılıyordu.
- **Önbellek:** `giy.sh` bütün resimleri işler (≈2 dk) ve `taban.npz` yazar; `ek.sh` yalnız dirsekleri ekler (≈30 sn). Sonra her zaman `kabar.py`, `kapa.py`.
- **Gölgeler** `kar(maske, değer)` ile kenarsız karışır; büyük ağırlık ekleme yöntemi köşeli leke bırakıyordu.
- **Yüz:** `bas_kalip.py` sonunda hafif kaş, burun, çene hattı (şiddet .72). Fazlası bulanık yüz gibi duruyor.
- **Nabız:** ayaktayken güç .38 ile çarpılır, dipte tam.

### 3. turun sonu (26 Aralık, 08:30) — en güncel hâl
- **Duruş:** `B poz_squat4.py -- gv4.npz 9 33 87 33 11 pz13.npz` → `et.py gv4.npz pz13.npz e19h.npz .018 7` → `duzelt.py e19h.npz e19d.npz` → `son_duzelt.py e19d.npz e19.npz pz13.npz`. Kareler: `ara.py e19d.npz pz13.npz ar19h.npz 40` → `son_duzelt.py ar19h.npz ar19.npz ar19h.npz`. Kollar omuz genişliğinde paralel, parmaklar düz, ayaktayken başparmak ele yakın.
- **`son_duzelt.py` (duruş verilince):** omuz–boyun eğimi, ense, topuk (içeri alınır, yuvarlanır) ve boynun üst halkası. Halka kafanın dışında kalırsa ensede "bone" çizgisi görünür.
- **Boyama sırası:** `ek.sh` (dirsek, kalça, ayak, el, diz; ≈40 sn) → `kabar.py` → `kapa.py`. Ayak parmakları `fa25` önden boyamasından gelir; yandan boyamalar parmak bölgesinde kapalıdır (parmaklar kayıyordu). Boyama bulunmayan parmak araları düz gri kalır.
- **Kas seçimi ayrı doku:** `TDD=td_h.npy` ile başka parlama haritası kullanılır (90/90: büyük ve yan kalça ana, iç uyluk yardımcı). `giydir.maske(O, ana, yar)`.
- **Aynı anda tek Blender:** kare çizilirken ikinci çizim başlatılınca ikisi de duruyor gibi yavaşlıyor.
- **Puanlar:** kör denetçiler 6,5 → 8 (uygulama resmi 8,5; "telefon boyunda yayınlardım"); Astra 6.3 7,2–7,4 (hedef ≈8,5). Kalan: önkol çizgileri halat gibi, eller sade, yüz yandan.
- **90/90 aynı figürle:** `d90/b60.py` (60 kare) → `son_duzelt.py d90h60.npz d90t.npz d90h60.npz` → `TDD=td_h.npy SEV=2 bash bes.sh d90t.npz d90t.npz h2 0…59 0:1.25:3.35:.30,35:1.25:3.85:.30 1080 14` → `nabiz.py h2 35 çıktı.mp4 mor esit` (`esit`: iki ucu aynı olan hareket). `taban_ayak.py td.npy td_h.npy` ayak tabanını düz deri yapar; `ek.sh` sonrası yeniden çalıştırılır.

## 4. tur (27 Aralık gecesi) — kullanıcı beğenmedi, geçerli olan 3. tur (`d020f0d`)

Kullanıcı 3. tura 6,9 verdi: popo sivri, renk göz yorucu, lifler ve el/ayak gerçek değil. Bu turda dokunun üstüne yeni bir katman zinciri geldi.

- **Doku zinciri:** `bash doku.sh` (hepsi, ≈70 sn) veya `lif.py` değişmediyse `bash doku2.sh` (≈45 sn; bir adım hata verirse durur). Sıra: `lif.py` (bütün vücutta ince lif) → `dikis.py` (doku parçaları arasındaki ton basamağı) → `taban_ayak.py` → `ayakb.py` (bilek; tonu 3B konumdan hesaplar, yoksa parça sınırı "çorap çizgisi" olur) → `el.py` (kiriş, boğum) → `ayakk.py` (ayak üstü kirişleri, tırnak, alt bacak kirişleri, kalçadaki açık lekenin eşitlenmesi) → `maske.py` (renk yalnız bütün kasta) → `kabar4.py`.
- **Squat duruşu:** `uzat.py pz13.npz pz14.npz` (kol ×1,14, el ×1,05, parmaklar düz) → `et.py gv4.npz pz14.npz e21h.npz .018 7` → `duzelt.py` → `son_duzelt.py … pz14.npz`. Video: `ara.py e21d.npz pz14.npz ar79h.npz 79` → `son_duzelt.py ar79h.npz ar79.npz ar79h.npz` (79 kare, 50 fps; her kare tam bir kez, yoksa takılır).
- **90/90:** `d91/` içinde `. ayar.sh`; `poz_d2.py` → `et.py … .018 7 1` (sondaki 1 = yer teması; ikiye bölme, 25 mm sıçrama yapıyor) → `b61.py et.npz poz.npz d61h.npz 72` = 142 karelik tam döngü. `eris2.py` elin yere değip değmediğini ve bilek açısını ölçer. `dz.npz` (oturuş yüksekliği) masaüstü yedeğinde.
- **`son_duzelt.py` insan oranları:** popo, uyluk, topuk, kemer; ayak 30,2 → 28,1 cm ve 12,6 → 10,3 cm (1,85 m boya göre; "kürek gibi ayak" bundanmış). El, diz ve ayak ayrıntısını (`detail`) Astra yazdı, ölçüyle doğrulandı.
- **`isik.py`:** Astra'nın sürümü; kas ortası parlak, hale dar. `et` = renk gücü.
- **`nabiz4.py ÖNEK AÇI çıktı.mp4 [mor] [dongu]`:** ışık harekete bağlı. Squat'ta ayakta sönük, dipte tam; `dongu` 90/90'ın tam döngüsü, iki uçta kısa bekleme.
- **Açılar:** squat `60:1.6:4.7:.90`, `90:1.4:…`, `140:1.4:…` (`LENS=82`); 90/90 `40:2.9:5.2:.36`, `8:3.0:5.2:.36` (`LENS=108`, `TDD=td_h.npy`). Yüksek kamera kolları ayırır ve kaldırılan uyluğun "kesik" görünmesini önler.
- **Astra'yı yapımda kullanma:** ayrı kopya klasör + `codex exec --sandbox workspace-write -C klasör`; ağ yok; Blender'ı kendisi çalıştırıp resmine bakabiliyor (29 Aralık'ta denendi: `blender.exe -b --factory-startup`, `view_image`), ölçülebilir sınırlar verilir, sonuç önce ölçülür sonra yan yana çizilir.
- **Zemin (`gorunum5.py`):** ışık havuzu + temas gölgesi (AO). Zemin fazla koyu olunca gölge görünmüyor ve figür havada duruyor sanılıyor.
- **Işık ve lif:** `isik.py`'de ince ayrıntı ayrı toplanır (`fine`) ve tavan .86'dır; yükseltilirse lifler ışığın içinde kaybolur.
- **Eleştiriyi önce ölç:** "topuk havada" (ölçü 3 mm) ve "gövde donuk" (ölçü: göğüs 27°, baş 48°, leğen 59° dönüyor) yanlış çıktı. "90/90 ortasında diz düz" de yanlış (ölçü: hep 89–105°); ön kamera (8°) uyluğu kısaltıp bacağı düz gösteriyor, sonraki turda açı değişmeli. Aynı işe verilen puanlar ±0,4 oynuyor.
- **Puanlama:** `kare4.sh NO` tam kadraj sayfa üretir. Resimle ve resimsiz iki kez puanlat.
