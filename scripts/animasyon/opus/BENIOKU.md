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
