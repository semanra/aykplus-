# Hareket görselleri (v63)

Uygulamadaki görseller: `img/hareket/<no>.webp` (1024×576, şeffaf zemin, iki panel: başlangıç → bitiş).
Eşleme (hareket adı → görsel numarası): `harita.json` → `src/app/30-gorsel.js` içindeki `EX_IMG`.
16 hareket başka bir hareketin görselini kullanır (aynı hareket, farklı ad); bu yüzden 292 ad, 276 görsel.
v70: küçük kas grupları için 9 yeni görsel (293–301): kaynak adaylar `tasarimlar/hareket-yeni/aday/`, seçilenler
`python scripts/gorsel/yeni_v70.py 293=293-gem-3.jpg ...` ile masaüstü kaynağa kopyalanır ve aynı işlemle webp'ye çevrilir (301 ad, 285 görsel).
v79: 18 görsel daha (302–319, hepsi ChatGPT; seçimler `302=302-gpt-1.png 304=304-gpt-2.png 305=305-gpt-3.png 314=314-gpt-2.png`, diğerleri `-gpt-1`) aynı betikle (319 ad, 303 görsel).

v98: 10, 126, 133, 148 yeniden çizildi (Gemini Pro; `10-gem-2.png`, `126-gem-3.png`, `133-gem-1.png`, `148-gem-2.png`). Makine çerçevesindeki beyaz boşluklar `isle.HOLES` noktalarıyla saydamlaştırılır.
v98 ek (24 Aralık): `3-gem-2 11-gem-1 12-gem-1 36-gem-1 68-gem-3 76-gem-1 82-gem-2b 89-gem-2 91-gem-2 122-gem-1 145-gem-1 155-gem-3 168-gem-1 170-gem-3` (hepsi `.png`; 82 ve 170 elle birleştirildi / oku silindi).
Sert kenarlı düz gri yer gölgesi `isle.FLOOR` ile silinir (değer: silmenin başladığı yükseklik oranı); aynı gri olan arkadaki ayak `isle.KEEP` kutusuyla korunur. Yeni görsel eklenince koyu zeminde ayaklara bak.
Masaüstü arşivi yoksa `yeni_v70.py` geçici klasörden işler.

v99: mobilite görselleri (189–292, 104 dosya) lavantadan elektrik mora çevrildi: `python scripts/gorsel/mor_v99.py <asıl klasörü> <çıktı klasörü>`.
Asıllar (lavanta) git'te: `6e17b2f:img/hareket/<no>.webp`. Gri çizim ve saydamlık değişmez. **Drive'daki ham kaynaklar hâlâ lavantadır:** 189–292'den biri
`isle.py` / `yeni_v70.py` ile yeniden üretilirse bu betikten de geçirilir. **190** ayrıca `onar_190.py`'den geçer (sol figürün solan karnı aynadan tamamlanır). Değişen numara `sw.js` `IMG_CHANGED` listesine girer.

## Kaynak
Ham görseller (Gemini / ChatGPT, beyaz zemin, büyük boy) depoda DEĞİL: kullanıcının masaüstü
`AYK+ Egzersizler/<no>..jpg` (+ 5 ilk deneme `Gemini_Generated_Image_*.jpg`: 1, 19, 20, 23, 32). Takip tablosu:
masaüstü `AYK+ Hareket Görselleri Takip.xlsx` (sayfa "Hareketler": No, ad, durum, ortak görsel).

## İşleme (`isle.py`, `hepsi.py`)
1. Arka plan: kenara değen ya da büyük saf beyaz alanlardan başlayıp keskin kenarı geçmeden yayılan bölge (`GRAD`);
   yumuşak kenarlı yer gölgeleri ayrıca eklenir (`SHADOW_*`; makine/figür kenarı serttir, gölge kenarı yumuşak).
2. Renkten saydamlığa: beyaz üstünde aynı görünür; renkli parıltı ve oklar koyu zeminde de dolu kalır.
3. Yanlış yönlü oklar silinir: 3, 21, 36, 66, 67, 85, 104 (`ARROWS`; çevresi tamamen arka plan olan renkli parça).
4. 19: makinedeki leke elle düzeltildi (`19_duzeltilmis.png`, betik oturum klasöründeydi; direk parçası yukarıdan kopyalandı).
5. Hafif açık kenar (`HALO`): ince koyu kablolar koyu temada da görünsün.
6. İçeriğe göre kırpılır, 1024×576'ya %5 boşlukla ortalanır, webp kalite 78 (toplam ~16 MB, ortalama ~58 KB).

Bilinen, kabul edilen: makine çerçevesinin içinde kalan küçük beyaz alanlar koyu temada beyaz görünür (otomatik
silme figürdeki parlak yerleri de siliyordu); bazı yer gölgelerinde küçük beyaz parçalar; 292'de beyaz masa yüzeyi saydam.

Önizleme: `python onizle.py <dosya.webp>` → koyu ve açık zeminde `_on.png`.

## Ölçü rehberi görselleri (v64, `olcu.py`)
Kaynak: masaüstü `AYK+ Ölçü Görselleri/olcu-<anahtar>.png` (ChatGPT, 1254×1254, beyaz zemin). `python scripts/gorsel/olcu.py`
→ `img/olcu/<anahtar>.webp` (720×720, şeffaf). bel/kalça/göğüs: sıkı ayar (`GRAD` 2, gölge birleştirme kapalı; yoksa açık renkli
uyluklar da silinir) ve yer gölgesi alttan kırpılır; kol: gövdenin düz kesildiği sağ kenar kırpılır.

## 3D kas haritası (v68, `kas_3d.py`)
Kaynak: `tasarimlar/_paylasim/3d/kaynak-3d-gemini-tam.jpg` (Gemini Pro, 24 Kasım 2026; 3D görünümlü, gölgeli, her kas grubu ayrı renk, siyah zemin; 13 grup).
`python scripts/gorsel/kas_3d.py` → `img/kas-3d-etiket.png` (palet PNG, renk = gri indeks×17; 0 zemin, 1 gövde, 2.. = `MUSCLES` sırası)
+ `img/kas-3d-isik.webp` (gri ışık). Kas tondan tanınır, yakın renkler konuma göre ayrılır (karın alt → kalf, biceps bacakta → iç bacak,
triceps/göğüs alt bacakta → kaval, ön kol boyunda → boyun); kırıntı temizliği yalnız renkli piksellerde, 150 px altı kopuk parça
çevresine katılır. Kontrol görseli `tasarimlar/_paylasim/3d/etiket-kontrol-uretim.png`. Boyama `src/app/32-kas-harita.js`.
(v67'nin düz `kas_harita.py` / `img/kas-harita.png` dosyaları v68'de kaldırıldı.)
