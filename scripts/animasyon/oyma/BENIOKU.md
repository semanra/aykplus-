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
