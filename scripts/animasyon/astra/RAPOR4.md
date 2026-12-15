# AYK+ · Squat, 4. tur

[Çapraz video](squat_capraz.mp4) · [Yan video](squat_yan.mp4) · [Gemini ile yan yana](hedef_karsilastirma.png) · [Anatomi karşılaştırması](karsilastirma.png)

**Teşhis**  
Çizime gömülü ışık, figür büküldüğünde yüzeyle birlikte taşınıyordu. Önceki pozlarda ayaklar dönebiliyor, eller geriliyor, kasık ve diz arkası sıkışıyordu.

**Yüzey ve hareket**  
Çizimdeki kas sınırlarını izleyip iç mesafeden kabartma, gradyan tensöründen lif yönü çıkardım. Mat gri yüzeyde iskeletten önce yer değiştirme, ince ayrıntıda teğet uzayı normal haritası kullandım. Olukların kapanma payını kabartmadan hesapladım. Işığı sahne üretiyor. Düz maske, kulaklar ve ense profilini yeniden modelledim. 13 grubun bağımsız #1FD1C1 vurgusu döngüde iki kez nabız veriyor.

Ayakları sabitledim. Dizleri ikinci ve üçüncü ayak parmağının ortasına yönelttim. Omuz, pelvis ve diz arkası için düzeltici şekiller kullandım. Gövde önce eğiliyor, kollar hafif gecikmeyle uzanıyor. Ana hareket 38 kare iniş, 6 kare dip, 29 kare kalkış ve birleşimde 11 kare üst beklemeden oluşuyor.

**Kontrol**  
İki sabit kameradan tam döngü provalarını ve 12’şer kareyi inceledim. [Çapraz](kontak_capraz.png) · [Yan](kontak_yan.png) · [84 kare ölçüm](hareket_olcum.csv)

Ayak bilekleri arası 41 cm, ayaklar 18° dışa dönük. Diz aralığı 415,06–559,44 mm, ayak doğrultusundan en büyük yatay sapma 0,007 mm’den az. En büyük taban hareketi 0,011 mm’den az. Gövde eğimi dipte 41,1°. Kemik uzunluğu hatası 0,017 mm’den az.

İki MP4’ü yeniden açıp 168 kareyi kontrol ettim. Her biri 720 × 720, 24 fps, 84 kare, 3,5 sn, H.264 yuv420p. İlk ve son kareler birebir aynı. Ayakta figür yüksekliği 35° kamerada %81,4, yanda %82,6. Video ayarında 84 karede gövde ağında kesişim bulunmadı.

**Kalan farklar**  
[Siluet örtüşmesi](silu_karsilastirma.png) önde %93,21, arkada %93,24, yanda %95,96. [45 banttan](olcum.csv) 41’inde fark %3’ün altında. Önde boyun/trapez %4,56 geniş, ayak bileği %3,69 dar. Yanda omuz %3,62 ve baş %3,28 geniş. Kalan görsel farklar özellikle alt bacakta, ayakta ve dipte iç uylukta daha az ayrıntı ve yakın profilde kulak arkasındaki ince ton geçişi. Video için kullanılmayan ikinci alt bölümleme düzeyinde, sınanan 11 karenin 4’ünde diz arkasında toplam 46 üçgen çifti kesişti.

**Üretim ve değişiklikler**  
`scripts/animasyon/uret.ps1 -DokuHazir` hazır haritalarla çalışır. Parametresiz çağrı dokuları da üretir. Son ışık, baş ve diz ayarlarını kayıtlı sahnelere `build/tmp/yenile.py` ile de uyguladım. Sahneler `build/animasyon/sema/ayk.blend` ve `build/animasyon/final/squat.blend`.

- Yüzey ve baş — `bolge.py`, `anatomi.py`, `heykel.py`, `sema_malzeme.py`
- Hareket — `squat.py`, `duzeltici.py`, `temas.py`, `oynat.py`
- Üretim ve denetim — `uret.ps1`, `kontak.ps1`, `hedef.ps1`, `video.py`, `dogrula.py`, `kontrol.py`
