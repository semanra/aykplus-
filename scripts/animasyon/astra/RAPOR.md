# AYK+ anatomik figür

- **Biçim** — `scripts/animasyon/heykel.py` gövde derinliğini ve uyluk hacmini azalttı. Baş, çene, kaş, burun, elmacık ve kulak kesitlerinden yeniden modellendi. Baş ayrı bir ağ olarak mevcut `head` kemiğine bağlı.
- **Yüzey** — `yuzey_disa.py` ve `lif.py` kas yönlerini, olukları ve açık tendonları 4096² UV dokularına işliyor. `sema_malzeme.py` mat gri yüzeyi, siyah fonu ve aydınlatmayı kuruyor. Kabartma 14 mm’den 6,2 mm’ye indirildi. Alt bölme ve kabartma iskeletten önce çalışıyor.
- **Vurgu** — `tx_kas.png` içindeki 13 grup korunuyor. Örnek squat için ön bacak %100, arka bacak ve kalça %65, iç bacak %36 seçildi. #1FD1C1 nabız 1,75 saniyede %62–100 arasında değişiyor.
- **Kontrol** — Altı EEVEE çıktısı 720×720. Tam boyda açıları koruyup kamerayı 3,01 m’ye yaklaştırdım. `squat.py` ile üç pozda iskelet ve baş bağlantısı sınandı. Tam animasyon render edilmedi.
- **Kalan farklar** — Oranlar referansa gözle yaklaştırıldı. Yakın profilde baş ve boyun birleşimi seçiliyor. Omuz ve diz çevresindeki lifler Gemini karelerinden daha düzenli görünüyor.

Sahne `build/animasyon/sema/ayk.blend` içinde. Verilen `karakter.blend` ve `tx_kas.png` ile yeniden üretmek için PowerShell’de `.\scripts\animasyon\uret.cmd` çalıştırılır. Vurgu grupları `VURGU` ortam değişkeninden JSON olarak okunur. `{}` tüm vurguları kapatır.