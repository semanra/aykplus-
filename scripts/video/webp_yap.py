# Blender karelerinden (kare_####.png, şeffaf) döngülü animasyonlu WebP. Kullanım: python webp_yap.py <klasör> <çıktı.webp> [boyut]
import sys, glob, os
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
size = int(sys.argv[3]) if len(sys.argv) > 3 else 384
frames = [Image.open(f).convert("RGBA").resize((size, size), Image.LANCZOS) for f in sorted(glob.glob(os.path.join(src, "kare_*.png")))]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=1000 // 24, loop=0, quality=80, method=6, lossless=False)
print(out, len(frames), "kare", round(os.path.getsize(out) / 1024), "KB")
