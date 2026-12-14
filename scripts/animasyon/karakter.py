# AYK+ hareket animasyonu: karakter + kas bölgeleri + sahne (Blender 5.3 + MPFB 2)
# Çalıştırma: blender --background --python scripts/animasyon/karakter.py
# Çıktı: build/animasyon/ (karakter.blend + kontrol görüntüleri)
import bpy, os, math, sys
from mathutils import Vector, Matrix

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "build", "animasyon")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak  # noqa: E402

from bl_ext.blender_org.mpfb.services.humanservice import HumanService

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# --- insan: atletik yetişkin erkek (MPFB makro değerleri 0..1)
macro = {
    "gender": 1.0, "age": 0.5, "muscle": 1.0, "weight": float(os.environ.get("KILO", "0.68")),
    "proportions": 1.0, "height": 0.6, "cupsize": 0.5, "firmness": 0.5,
    "race": {"asian": 0.33, "caucasian": 0.34, "african": 0.33},
}
body = HumanService.create_human(macro_detail_dict=macro, feet_on_ground=True, scale=0.1)
rig = HumanService.add_builtin_rig(body, "default", import_weights=True)
body.name = "AYK_Govde"; rig.name = "AYK_Iskelet"
for p in body.data.polygons:
    p.use_smooth = True

# --- kas bölgeleri (uygulamadaki MUSCLES ile aynı adlar) -> nokta öznitelikleri
ortak.kas_bolgeleri_olustur(body, rig)

sub = body.modifiers.new("Yumusat", "SUBSURF")
sub.levels = 1; sub.render_levels = 2

ortak.malzeme_kur(body)
ortak.sahne_kur()
ortak.dinlenme_pozu(rig)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "karakter.blend"))

# --- kontrol görüntüleri: 1) normal görünüm 2) bölge haritası 3) örnek vurgu
sc = bpy.context.scene
for aci, ad in ([] if os.environ.get("GORSEL") == "0" else ((0, "on"), (35, "capraz"), (90, "yan"), (180, "arka"))):
    ortak.kamera(aci)
    ortak.vurgu_ayarla(body, {"Ön Bacak": 1.0, "Arka Bacak & Kalça": 1.0, "İç Bacak": 0.5, "Karın": 0.35})
    sc.render.filepath = os.path.join(OUT, f"karakter_{ad}.png")
    bpy.ops.render.render(write_still=True)
    ortak.bolge_haritasi_goster(body, True)
    sc.render.filepath = os.path.join(OUT, f"bolge_{ad}.png")
    bpy.ops.render.render(write_still=True)
    ortak.bolge_haritasi_goster(body, False)
print("TAMAM")
