# v104 esneklik ölçümü görselleri: var olan hareket görsellerinin sağ yarısı (bitiş pozu), okları silinmiş → img/esneklik/<k>.webp
# Asıl görsellere dokunulmaz. Ölçü çizgisi 72-esneklik.js'te SVG ile çizilir (koordinatları bu görsellere göredir).
# Çalıştır: python scripts/gorsel/esneklik.py
import os
from PIL import Image, ImageFilter
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "img")
OUT = os.path.join(KOK, "esneklik"); os.makedirs(OUT, exist_ok=True)
def yari(n): return Image.open(os.path.join(KOK, "hareket", f"{n}.webp")).convert("RGBA").crop((512, 0, 1024, 576))
def sil(im, *kutular):
    for b in kutular: im.paste((0, 0, 0, 0), b)
    return im
one = sil(yari(198), (80, 150, 226, 213), (80, 212, 150, 240))
# ayak bileği: diz duvara gelsin diye gövde hafif öne yatırılır (yer çizgisi y = 512 sabit)
bilek = sil(yari(191).transform((620, 576), Image.AFFINE, (1, .22, -.22 * 512, 0, 1, 0), Image.BICUBIC), (405, 250, 520, 296))
omuz = sil(yari(261), (343, 183, 385, 285))
for ad, im in (("uzanma", one), ("bilek", bilek), ("omuz", omuz)):
    a = im.getchannel("A").filter(ImageFilter.MinFilter(3)); im.putalpha(a)   # kenardaki açık piksel sırası koyu temada beyaz noktalı görünüyordu
    p = os.path.join(OUT, ad + ".webp"); im.save(p, "WEBP", quality=86, method=6, alpha_quality=90); print(ad, im.size, os.path.getsize(p) // 1024, "KB")
