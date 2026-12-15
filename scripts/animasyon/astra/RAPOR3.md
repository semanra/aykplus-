# AYK+ · Anatomi, 3. tur

**Siluet IoU** ön %93,46 · arka %93,23 · yan %96,29. **45 ölçümün 43’ü %3 altında.** [Görünümler](karsilastirma.png) · [Siluet farkı](silu_karsilastirma.png) · [Kesitler ve satır hataları](olcum.csv)

Baş tepesi–taban arası 1.858 mm kabul edildi. Ön ve arka genişliklerin ortalamasına, profilde yalnız derinliğe göre 2 mm aralıklı kesitleri beş turda oturttum. Koltuk altı ve örtülü kol kenarlarında çizimden işaretlediğim noktaları kullandım. İlk kesitten son yüzeye omuz açıklığı 511,0 mm’den 494,6 mm’ye, ön kol genişliği 72,8 mm’den 79,6 mm’ye geldi.

| Bant ortalamasının mutlak hatası (%) | Ön | Arka | Yan |
|---|---:|---:|---:|
| Baş | 0,20 | 0,88 | 1,39 |
| Boyun ve trapez | **6,14** | 1,17 | 2,03 |
| Deltoid | 1,16 | 0,75 | 2,35 |
| Üst kol | 0,54 | 1,44 | 0,21 |
| Dirsek | 0,32 | 1,08 | 1,36 |
| Ön kol | 1,29 | 0,62 | 0,37 |
| El bileği | 0,21 | 0,18 | 0,08 |
| Göğüs | 2,23 | 1,41 | 0,01 |
| Bel | 1,35 | 1,24 | 0,44 |
| Kalça | 0,65 | 0,47 | 0,20 |
| Uyluk | 0,49 | 0,48 | 0,14 |
| Diz | 0,18 | 0,74 | 0,89 |
| Baldır | 1,77 | 0,98 | 1,24 |
| Ayak bileği | 2,58 | 2,21 | 1,51 |
| Ayak | 1,50 | **3,13** | 1,59 |

Deltoidde önden ve arkadan iki omuzun dıştan dışa açıklığı, yandan tek omuz derinliği ölçüldü. Diğer uzuv değerleri tek uzva ait. IoU, gri ortografik render ile verilen maskenin kesişim/birleşim oranı. Maskelerdeki koyu iç boşluklar da hesaba katıldı.

**Hareket.** Kemik adları ve hiyerarşi korundu. Eklemleri hizalamak için üst kol 32 mm, ön kol 63 mm kısaltıldı. Alt bölümleme ve kabartma Armature önünde. Altı omuz düzeltmesine diz bükülmesiyle çalışan karın–uyluk ve diz arkası düzeltmesi eklendi. Temel ağda omuzlar 84 karede, render ayrıntısında gövde ağı 0, 18, 24, 30, 34, 37 ve 42. karelerde tarandı. Kollar öndeyken de iki test geçti. Kesişme yok. Tam döngü render edilmedi.

**Kalan farklar.** Ön ve arka çizimde trapez ve ayak biçimleri farklı. El, çene ve topuklar birebir örtüşmüyor. Yakın planda kaynak çözünürlüğü ve yan doku geçişleri seçiliyor.

**Üretim.** `scripts/animasyon/uret.ps1` veya `uret.cmd` → `build/animasyon/sema/ayk.blend`. Biçim için `heykel.py`, `silu_oturt.py`, üç yönlü UV pişirme ve 13 gruplu nabız için `yuzey_disa.py`, `anatomi.py`, `sema_malzeme.py` güncellendi veya eklendi. Hareket ve kontrol dosyaları `duzeltici.py`, `temas.py`, `omuz_test.py`, `olcum.py` ve `karsilastir.ps1`.
