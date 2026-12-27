# Flow videosuna kas parlaması ekleme (27 Aralık 2026)

Google Flow'dan çıkan renksiz figür videosunun üstüne, kredi harcamadan, çalışan kasın rengi eklenir. İlk örnek: 90/90 (6 numaralı video → 22 numara).

1. Kareler `k.npy` olarak saklanır (kare, yükseklik, genişlik, 3). 90/90 ileri-geri oynadığı için 128 karenin 64'ü ayrı; kalanı `127-i`.
2. `izg.py`: seçilen kareyi büyütüp ızgarayla çizer; kasın köşe noktaları buradan okunur.
3. `maske6b.py`: 4 karede bir çokgen maske (`A` iç uyluk, `H` kalça yanı); aradaki kareler iki yönden optik akışla taşınır → `m6.npz`. `maske6.py` ortak işlevler ve ilk noktalar.
4. `isik6.py`: renk, videonun kendi ışığından hesaplanır (çizgi ve lifler altta kalır, koyu gölgede renk söner), küçük hale ve harekete bağlı nabız → mp4.

Yalnız uçlardan taşımak yetmedi: bacak kasın önünden geçince maske kayıyor, 4 karede bir nokta gerekli. Girdi ve sonuç masaüstünde: `AYK-animasyon-deneme/flow6`.
