# AYK+ hareket animasyonu: vücut ağırlığıyla squat (3,5 sn döngü, 24 fps)
# Önce karakter.py çalışmış olmalı (build/animasyon/karakter.blend).
# Çalıştırma: blender --background build/animasyon/karakter.blend --python scripts/animasyon/squat.py [-- --kontrol]
import bpy, os, sys, math
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak  # noqa: E402
from ortak import eklem, nisan, dondur, poz_sifirla, kollar_yanda

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("ANIM_CIKTI") or os.path.join(KOK, "build", "animasyon", "squat")
os.makedirs(OUT, exist_ok=True)
KONTROL = "--kontrol" in sys.argv

rig = bpy.data.objects["AYK_Iskelet"]; body = bpy.data.objects["AYK_Govde"]
FPS, KARE = 24, 84

# --- dinlenme ölçüleri
poz_sifirla(rig)
R = {}
for s in ("L", "R"):
    R["kalca" + s] = eklem(rig, "upperleg01." + s)
    R["diz" + s] = eklem(rig, "lowerleg01." + s)
    R["bilek" + s] = eklem(rig, "foot." + s)
    R["parmak" + s] = eklem(rig, "toe3-1." + s)
UYLUK = (R["dizL"] - R["kalcaL"]).length
BALDIR = (R["bilekL"] - R["dizL"]).length
KALCA_MERKEZ = (R["kalcaL"] + R["kalcaR"]) / 2

# --- hareket hedefleri (alt noktada)
DIZ_Z = R["dizL"].z
ALT_KALCA_Z = DIZ_Z + 0.035          # uyluk yere paralelin hemen üstü
ALT_GERI = 0.24                       # kalça topuk hizasının bu kadar arkasına (m)
ALT_EGIM = 38.0                       # gövdenin öne eğimi (derece)
DIZ_DISA = 0.20                       # diz ayak ucu yönünde (hafif dışa)


def egri(t):
    """t: 0..1 döngü zamanı -> derinlik 0..1 (iniş 1,5 sn, altta 0,25 sn, kalkış 1,25 sn, ayakta 0,5 sn)."""
    s = t * KARE / FPS
    yumusak = lambda x: x * x * (3 - 2 * x)
    if s < 0.25:
        return 0.0
    if s < 1.75:
        return yumusak((s - 0.25) / 1.5)
    if s < 2.0:
        return 1.0
    if s < 3.25:
        return 1.0 - yumusak((s - 2.0) / 1.25)
    return 0.0


def diz_coz(kalca, bilek, yon):
    d = (bilek - kalca); L = d.length
    u = d / L
    L = min(L, UYLUK + BALDIR - 1e-4)
    x = (UYLUK ** 2 - BALDIR ** 2 + L ** 2) / (2 * L)
    h = math.sqrt(max(UYLUK ** 2 - x * x, 0.0))
    w = Vector(yon); w = (w - u * w.dot(u)).normalized()
    return kalca + u * x + w * h


def aci(a, b, c):
    return math.degrees((a - b).angle(c - b))


def poz(p):
    poz_sifirla(rig)
    kollar_yanda(rig)
    k = 0.0
    # 1) gövde + kalça: kökü kalça merkezi etrafında öne eğ, aşağı ve geri taşı
    egim = ALT_EGIM * p
    dondur(rig, "root", (1, 0, 0), egim, merkez=KALCA_MERKEZ)
    asagi = (KALCA_MERKEZ.z - ALT_KALCA_Z) * p
    geri = (R["bilekL"].y + ALT_GERI - KALCA_MERKEZ.y) * p
    pb = rig.pose.bones["root"]
    from mathutils import Matrix
    pb.matrix = Matrix.Translation(rig.matrix_world.inverted().to_3x3() @ Vector((0, geri, -asagi))) @ pb.matrix
    ortak._guncelle()
    # 2) bacaklar: ayak yerde sabit, diz ayak ucu yönünde
    olc = {}
    for s, sx in (("L", 1), ("R", -1)):
        kalca = eklem(rig, "upperleg01." + s)
        diz = diz_coz(kalca, R["bilek" + s], (DIZ_DISA * sx, -1, 0))
        nisan(rig, "upperleg01." + s, kalca, eklem(rig, "lowerleg01." + s), diz - kalca)
        nisan(rig, "lowerleg01." + s, eklem(rig, "lowerleg01." + s), eklem(rig, "foot." + s), R["bilek" + s] - diz)
        nisan(rig, "foot." + s, eklem(rig, "foot." + s), eklem(rig, "toe3-1." + s), R["parmak" + s] - R["bilek" + s])
        olc[s] = (kalca, diz)
    # 3) kollar: inerken öne, omuz hizasına (denge)
    q = min(1.0, p * 1.5)
    k = q * q * (3 - 2 * q)
    for s, sx in (("L", 1), ("R", -1)):
        hedef = Vector((0.16 * sx, 0.04, -1)).lerp(Vector((0.07 * sx, -1, 0.02)), k)
        nisan(rig, "upperarm01." + s, eklem(rig, "upperarm01." + s), eklem(rig, "lowerarm01." + s), hedef)
        nisan(rig, "lowerarm01." + s, eklem(rig, "lowerarm01." + s), eklem(rig, "wrist." + s),
              hedef + Vector((-0.04 * sx, -0.12 * (1 - k), 0)))
    # 4) baş: bakış ileri; parmaklar rahat
    dondur(rig, "neck01", (1, 0, 0), -egim * 0.55)
    ortak.parmaklar_rahat(rig, buk=10 * (1 - k))
    # ölçüm (form kontrolü)
    kalca, diz = olc["L"]
    omuz = eklem(rig, "upperarm01.L")
    return {
        "diz": 180 - aci(kalca, diz, R["bilekL"]),
        "kalca": 180 - aci(omuz, kalca, diz),
        "govde": math.degrees(Vector((0, 0, 1)).angle(omuz - kalca)),
        "topuk_kayma_mm": 0.0,
    }


if __name__ == "__main__":
    # --- animasyon: her kareye anahtar
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, KARE - 1
    rapor = []
    for f in range(KARE):
        p = egri(f / KARE)
        m = poz(p)
        # ayak kayması ölçümü (bilek dinlenme yerinden ne kadar oynadı)
        m["topuk_kayma_mm"] = max((eklem(rig, "foot." + s) - R["bilek" + s]).length * 1000 for s in "LR")
        rapor.append((f, p, m))
        for pb in rig.pose.bones:
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion" if pb.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)

    with open(os.path.join(OUT, "form_raporu.txt"), "w", encoding="utf-8") as fh:
        fh.write("kare\tderinlik\tdiz_buk\tkalca_buk\tgovde_egim\tbilek_kayma_mm\n")
        for f, p, m in rapor:
            fh.write(f"{f}\t{p:.2f}\t{m['diz']:.1f}\t{m['kalca']:.1f}\t{m['govde']:.1f}\t{m['topuk_kayma_mm']:.1f}\n")
    alt = max(rapor, key=lambda r: r[1])[2]
    print(f"ALT NOKTA: diz {alt['diz']:.1f}°, kalça {alt['kalca']:.1f}°, gövde eğimi {alt['govde']:.1f}°")
    print("EN FAZLA BILEK KAYMASI mm:", max(r[2]["topuk_kayma_mm"] for r in rapor))

    ortak.vurgu_ayarla(body, {"Ön Bacak": 1.0, "Arka Bacak & Kalça": 1.0, "İç Bacak": 0.45})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "squat.blend"))

    # --- kontrol: alt noktada 4 açıdan sabit görüntü
    alt_kare = max(rapor, key=lambda r: r[1])[0]
    sc.frame_set(alt_kare)
    for a, ad in ((0, "on"), (35, "capraz"), (90, "yan"), (180, "arka")):
        ortak.kamera(a, mesafe=3.3, yukseklik=0.95, hedef_z=0.72)
        sc.render.filepath = os.path.join(OUT, f"alt_{ad}.png")
        bpy.ops.render.render(write_still=True)

    if not KONTROL:
        sc.render.image_settings.file_format = "PNG"
        for a, ad in ((35, "capraz"), (90, "yan")):
            ortak.kamera(a, mesafe=3.3, yukseklik=0.95, hedef_z=0.78)
            sc.render.filepath = os.path.join(OUT, ad, "kare_")
            bpy.ops.render.render(animation=True)
        ortak.kamera(35, mesafe=3.3, yukseklik=0.95, hedef_z=0.78)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "squat.blend"))
    print("TAMAM")
