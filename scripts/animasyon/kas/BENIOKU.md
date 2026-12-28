# Kas modeli: gerçek kaslı 3D figür (28 Aralık 2026)

Model `human-muscle-rig` 1.2.0, erkek (328 ayrı kas, kemik, kiriş; 118 eklem; squat, şınav, barfiks ve crunch klipleri hazır). Kullanıcı indirmeye izin verdi; dosya depoda değil: `Project AYK+/3d-model/`.

**Lisans CC BY 4.0. Bu modelden çıkan bir görüntü uygulamaya girerse şu yazı Profil'deki lisans bölümüne konur:**
human-muscle-rig © 2026 Robin Neubauer, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Adapted from BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International (https://dbarchive.biosciencedbc.jp/en/bodyparts3d/).

B = Blender 5.3 `blender.exe -b`; MODEL = zip'in açıldığı klasör.
1. `B -P ac.py -- rig.blend MODEL` → modeli Blender dosyasına çevirir.
2. `B rig.blend -P dolgun.py -- MODEL ayk.blend rig2.blend` → sporcu dolgunluğu (kemik ekseninden dışarı, kas araları korunur), ellere ve ayaklara ince deri, eski figürün başı, her kasın kendi lif yönü.
3. `EN=800 BOY=1000 ORN=32 B rig2.blend -P gor.py -- ÖNEK kare:açı:yükseklik:uzaklık:kamera_yük:yan …` → resim + kas maskesi (kare başına ~11 sn, GTX 1650). `KLIP=push_up` başka hareket. Çalışan kaslar `ANA` / `YAR` listesinde (kas numaraları modelin json'ında; örtülü yerler için `patches` numaraları da eklenir).
4. `birles.py DEPO çıktı.png önek…` → koyu zemin, dış çizgi, parlama (`../opus/isik.py`).

Kalan: karın bölmeleri zayıf, parmaklar ince, dipte dizin iç yanında kırışık. Yeni hareket = eklem açıları (json `dof`).
