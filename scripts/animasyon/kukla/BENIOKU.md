# Kukla: iki pozlu çizimden animasyon (28 Aralık 2026 gecesi)

Uygulamadaki `img/hareket/<no>.webp` çizimi (başlangıç → bitiş) yeniden çizilmez, **bükülür**. Kredi, indirme ve ekran kartı gerekmez.

1. Vücut katmanlara ayrılır (gövde, uzak bacak, yakın bacak, kol, alet).
2. Her katmanda aynı yerin iki resimdeki noktası elle yazılır (sınır noktaları + birkaç iç nokta).
3. `arap()` ara duruşu bulur: her üçgenin dönmesi ayrı, esnemesi ayrı ara değer alır; uzuv kısalmaz, ayak yerinde kalır.
4. İki resim aynı ara duruşa getirilir, hareketin ortasında (%30–%70) birbirine karışır; küçük kaymayı optik akış kapatır. Kas rengi harekete göre yanar.

`python goblet.py` / `lateral.py` → `dizi.png`; `python video.py goblet` → `goblet.mp4`; `python yakin.py goblet x0 x1 y0 y1 .4,.5` yakın bakış. (numpy, scipy, opencv, pillow)

**Uygun:** yandan / önden, uzuvların düzlemde hareket ettiği hareketler (squat, yana açış, curl, leg extension, calf raise).
**Zor:** iki resimde gövdesi farklı çizilmiş olanlar (Romanian deadlift: kol ile bacak arasında beyaz leke, bar açısı değişiyor).
**Uygun değil:** gövdenin döndüğü hareketler (90/90, Russian twist, burpee): ara duruşta görünen yüzey iki resimde de yok.
**Bilinen pürüz:** geçişin ortasında birkaç kas çizgisi kısa süre üst üste gelir.
