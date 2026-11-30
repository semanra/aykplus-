# AYK+ — hareket videosu PİLOTU (30 Kasım 2026): Ters tutuş lat pulldown (Reverse grip lat pulldown).
# Amaç: Gemini/Veo'nun hep yanlış yaptığı tutuşu, hareketi matematikle kurarak garanti doğru göstermek.
# Hareket yakalama (mocap) YOK: eller bar üzerinde, avuç içi kişiye dönük (supinasyon), başparmaklar dışarıda; dirsek konumu
# iki kemikli ters kinematikle her karede hesaplanır. Basit manken (yuvarlak hatlı parçalar) + makine + kablo.
# Çalıştırma (ekransız):  blender -b -P scripts/video/pilot_lat_ters.py -- <çıktı_klasörü>
# Çıktı: kare_####.png (şeffaf) → aynı klasörde Python + Pillow ile döngülü WebP (scripts/video/webp_yap.py).
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["//cikti"]
OUT = ARGS[0]
YAKIN = "yakin" in ARGS   # tutuşu yandan, yakından gösteren ikinci kamera
FPS, FRAMES, SIZE = 24, 48, 512   # 2 sn döngü: 1 sn çekiş, 1 sn bırakış

# ---------------- sahne ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.film_transparent = True
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try: sc.render.engine = eng; break
    except Exception: pass
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = OUT.rstrip("/\\") + "/kare_"
world = bpy.data.worlds.new("dunya"); sc.world = world
try:
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
except Exception: pass

def mat(name, rgb, rough=0.55, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit is not None:
            for k in ("Emission Color", "Emission"):
                if k in b.inputs: b.inputs[k].default_value = (*emit, 1); break
            if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = 0.6
    return m
srgb = lambda h: tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (1, 3, 5))
M_SKIN = mat("manken", srgb("#C9CED6"), 0.45)
M_HAND = mat("el", srgb("#E4E7EC"), 0.4)
M_ACC = mat("vurgu", srgb("#1FD1C1"), 0.35, emit=srgb("#1FD1C1"))   # sırt (latissimus) vurgusu, uygulamanın turkuazı
M_MACH = mat("makine", srgb("#2A2A2E"), 0.6, 0.3)
M_BAR = mat("bar", srgb("#8A8F98"), 0.25, 0.9)
M_PAD = mat("ped", srgb("#141416"), 0.8)

def capsule(name, r, length, m, sx=1.0, sy=1.0):
    # tabanı orijinde, +Z yönünde uzanan yuvarlak uçlu silindir
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=24, location=(0, 0, length / 2))
    cyl = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=24, ring_count=12); s1 = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, length), segments=24, ring_count=12); s2 = bpy.context.object
    for o in (s1, s2): o.select_set(True)
    cyl.select_set(True); bpy.context.view_layer.objects.active = cyl
    bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.scale = (sx, sy, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    o.rotation_mode = "QUATERNION"
    return o
def box(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); return o

# ---------------- ölçüler (m) ----------------
UA, FA = 0.29, 0.27                 # üst kol, ön kol
SH = {+1: Vector((0.19, 0.03, 1.10)), -1: Vector((-0.19, 0.03, 1.10))}   # omuzlar (kişi -Y'ye bakıyor)
GRIP = 0.20                         # ters tutuş: omuz genişliği (dar), eller x = ±0.20
H_TOP_Z, H_BOT_Z = 1.60, 1.13       # bar üstte (kollar uzanmış) → göğüs üstü
H_TOP_Y, H_BOT_Y = -0.17, -0.15
PULLEY = Vector((0, -0.22, 2.30))

# ---------------- makine ----------------
box("kolon", (0.12, 0.12, 2.3), (0, 0.45, 1.15), M_MACH)
box("ust_kol", (0.1, 0.75, 0.1), (0, 0.1, 2.32), M_MACH)
box("koltuk", (0.42, 0.42, 0.08), (0, -0.05, 0.52), M_PAD)
box("koltuk_ayak", (0.08, 0.08, 0.5), (0, -0.05, 0.25), M_MACH)
box("diz_pedi", (0.46, 0.12, 0.1), (0, -0.40, 0.73), M_PAD)
box("ped_ayak", (0.06, 0.06, 0.7), (0, -0.40, 0.35), M_MACH)
box("zemin_ayak", (0.7, 1.2, 0.04), (0, 0.1, 0.02), M_MACH)
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.05, location=PULLEY, rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(M_BAR)

# ---------------- manken (gövde sabit, kollar hareketli) ----------------
pelvis = Vector((0, 0.0, 0.62))
torso = capsule("govde", 0.13, 0.42, M_SKIN, sx=1.35, sy=0.85); torso.location = pelvis
lats = capsule("lat_vurgu", 0.125, 0.26, M_ACC, sx=1.42, sy=0.7); lats.location = pelvis + Vector((0, 0.035, 0.12))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.105, location=(0, -0.01, 1.30), segments=32, ring_count=16)
head = bpy.context.object; head.data.materials.append(M_SKIN); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(0, -0.115, 1.30)); bpy.context.object.data.materials.append(M_SKIN)   # burun: yüz -Y'ye (bara) bakıyor
neck = capsule("boyun", 0.05, 0.1, M_SKIN); neck.location = (0, 0, 1.12)
for sgn in (+1, -1):   # oturan bacaklar: uyluk öne, baldır aşağı (diz pedinin altında)
    hip = Vector((0.1 * sgn, -0.02, 0.6)); knee = Vector((0.12 * sgn, -0.40, 0.62)); ankle = Vector((0.12 * sgn, -0.44, 0.1))
    for nm, a, b, r in (("uyluk", hip, knee, 0.075), ("baldir", knee, ankle, 0.055)):
        o = capsule(f"{nm}_{sgn}", r, (b - a).length, M_SKIN); o.location = a
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    for nm, a, r in (("omuz", SH[sgn], 0.065),):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=a, segments=24, ring_count=12); bpy.context.object.data.materials.append(M_SKIN); bpy.ops.object.shade_smooth()

arms = {}
for sgn in (+1, -1):
    up = capsule(f"ustkol_{sgn}", 0.048, UA, M_SKIN)
    lo = capsule(f"onkol_{sgn}", 0.04, FA, M_SKIN)
    # el: avuç plakası + başparmak. Yerel eksen: Z = parmak yönü (yukarı, barın üstünden kıvrılır), +Y = avuç içi yönü
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.05)); palm = bpy.context.object; palm.name = f"el_{sgn}"
    palm.scale = (0.085, 0.032, 0.1); bpy.ops.object.transform_apply(location=True, scale=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.055 * sgn, 0.01, 0.06)); th = bpy.context.object
    th.scale = (0.03, 0.025, 0.065); th.rotation_euler = (0, 0, 0); bpy.ops.object.transform_apply(location=True, scale=True)
    th.select_set(True); palm.select_set(True); bpy.context.view_layer.objects.active = palm; bpy.ops.object.join()
    palm = bpy.context.object; palm.data.materials.append(M_HAND); palm.rotation_mode = "QUATERNION"
    arms[sgn] = (up, lo, palm)

bar = capsule("bar", 0.016, 1.0, M_BAR); bar.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector((1, 0, 0)))
bar_tip_l = capsule("bar_uc_l", 0.03, 0.12, M_BAR); bar_tip_r = capsule("bar_uc_r", 0.03, 0.12, M_BAR)
cable = capsule("kablo", 0.006, 1.0, M_BAR)

def ik(S, H, pole):
    d = (H - S).length
    d = min(d, UA + FA - 1e-4)
    u = (H - S).normalized()
    H = S + u * d
    x = (UA * UA - FA * FA + d * d) / (2 * d)
    h = math.sqrt(max(0.0, UA * UA - x * x))
    v = (pole - u * pole.dot(u)).normalized()
    return S + u * x + v * h, H
def look(z_dir, y_hint):
    z = z_dir.normalized(); y = (y_hint - z * y_hint.dot(z)).normalized(); x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()
ease = lambda p: 0.5 - 0.5 * math.cos(math.pi * p)

for f in range(1, FRAMES + 1):
    ph = (f - 1) / FRAMES                     # 0 → 1 döngü
    k = ease(ph * 2) if ph < 0.5 else ease(2 - ph * 2)   # 0 üst → 1 alt → 0 üst
    hz = H_TOP_Z + (H_BOT_Z - H_TOP_Z) * k
    hy = H_TOP_Y + (H_BOT_Y - H_TOP_Y) * k
    hands = {}
    for sgn in (+1, -1):
        S = SH[sgn]; Ht = Vector((GRIP * sgn, hy, hz))
        # ters tutuşta dirsekler aşağı ve hafif öne iner (geniş tutuştaki gibi yana açılmaz)
        pole = Vector((0.35 * sgn, -0.55, -1.0))
        E, H = ik(S, Ht, pole)
        up, lo, palm = arms[sgn]
        up.location = S; up.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(E - S)
        lo.location = E; lo.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(H - E)
        # avuç içi KİŞİYE dönük (+Y): supinasyon. Parmaklar ön kol yönünde devam eder; başparmak dışta (sgn yönünde)
        palm.location = H; palm.rotation_quaternion = look(H - E, Vector((0, 1, 0)))
        for o in (up, lo, palm):
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        hands[sgn] = H
    mid = (hands[1] + hands[-1]) / 2 + Vector((0, 0, 0.09))   # bar avuçların üstünde, parmaklar barı sarar
    bar.location = mid - Vector((0.5, 0, 0)); bar.keyframe_insert("location", frame=f)
    for o, sx in ((bar_tip_l, -0.5), (bar_tip_r, 0.5)):
        o.location = mid + Vector((sx, 0, -0.06)); o.keyframe_insert("location", frame=f)
    cable.location = mid; cable.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(PULLEY - mid)
    cable.scale = (1, 1, (PULLEY - mid).length);
    for prop in ("location", "rotation_quaternion", "scale"): cable.keyframe_insert(prop, frame=f)
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        except Exception: pass

# ---------------- ışık ve kamera ----------------
def light(kind, loc, energy, size=1.0):
    d = bpy.data.lights.new(kind + "_isik", kind); d.energy = energy
    if hasattr(d, "size"): d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector((0, 0, 1.0)) - Vector(loc))
    return o
light("AREA", (-2.0, -2.2, 3.0), 500, 2.5)
light("AREA", (2.2, -1.0, 2.2), 220, 2.0)
light("AREA", (0.5, 2.5, 2.5), 300, 2.0)   # arka (kontur)
cam_d = bpy.data.cameras.new("kamera"); cam_d.lens = 50
cam = bpy.data.objects.new("kamera", cam_d); sc.collection.objects.link(cam); sc.camera = cam
if YAKIN:   # yandan, ellerin hizasından: avuç içi kişiye dönük, başparmak dışta
    cam_d.lens = 55
    cam.location = (-1.55, -0.55, 1.45)
    aim = Vector((0.0, -0.12, 1.36))
else:
    cam.location = (-2.6, -3.2, 1.55)
    aim = Vector((0, -0.05, 1.22))
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = look(cam.location - aim, Vector((0, 0, 1)))
bpy.ops.render.render(animation=True)
print("PILOT_BITTI", OUT)
