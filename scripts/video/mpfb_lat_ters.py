# AYK+ — hareket videosu denemesi 2 (30 Kasım 2026): MPFB2 (CC0) insan + Gemini videosundaki tarz.
# Ters tutuş lat pulldown, tek kare (en alt an) veya döngü. Kömür grisi manken, üstten sert ışık, siyah zemin,
# çalışan kas (sırt kanatları güçlü, pazu soluk) turkuaz ışık + hale.
# Çalıştırma: blender -b -P scripts/video/mpfb_lat_ters.py -- <çıktı_klasörü> [kare|dongu] [yakin]
import bpy, sys, math, os
from mathutils import Vector, Matrix, Euler
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["cikti"]
OUT = ARGS[0]; MODE = ARGS[1] if len(ARGS) > 1 else "kare"; YAKIN = "yakin" in ARGS
P = {k: float(v) for k, v in (a.split("=") for a in ARGS if "=" in a)}   # ayar=değer (deneme için)
TWIST = P.get("twist", 90.0)      # bileği ön kol ekseninde döndürme (derece): ters tutuş için
CURL = P.get("curl", 75.0)        # parmak bükme (derece, her eklem)
THUMB = P.get("thumb", 40.0)
FPS, FRAMES, SIZE = 24, 48, int(P.get("size", 768))
ACC = (0.122, 0.82, 0.757)         # #1FD1C1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.resolution_x = sc.render.resolution_y = SIZE
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = eng; break
    except Exception: pass
try:
    sc.eevee.taa_render_samples = int(P.get("samples", 48))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("ayar", e)
sc.render.image_settings.file_format = "PNG"
world = bpy.data.worlds.new("dunya"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1); bg.inputs[1].default_value = 0.0

# ---------------- insan ----------------
d = TargetService.get_default_macro_info_dict()
d.update(gender=1.0, muscle=0.95, weight=0.45, age=0.45, proportions=0.9, height=0.55)
human = HumanService.create_human(macro_detail_dict=d)
rig = HumanService.add_builtin_rig(human, "default")
# pürüzsüz yüzey
# yüzsüz manken başı: baş kemiğine bağlı yüz/kafa köşeleri gizlenir, yerine pürüzsüz yumurta baş (haritamızdaki gibi)
kafa = human.vertex_groups.new(name="kafa")
_FACE = ("head", "jaw", "special", "oris", "levator", "orbicularis", "oculi", "temporalis", "risorius", "tongue", "eye")
_fidx = {g.index for g in human.vertex_groups if g.name.startswith(_FACE)}
for v in human.data.vertices:
    if sum(g.weight for g in v.groups if g.group in _fidx) > P.get("hw", 0.5): kafa.add([v.index], 1.0, "REPLACE")
mk = human.modifiers.new("kafa_gizle", "MASK"); mk.vertex_group = "kafa"; mk.invert_vertex_group = True
_hb = rig.data.bones["head"]; _h0 = rig.matrix_world @ _hb.head_local; _h1 = rig.matrix_world @ _hb.tail_local
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0)
egg = bpy.context.object; egg.name = "bas"
egg.scale = (P.get("ex", 0.08), P.get("ey", 0.104), P.get("ez", 0.122)); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.shade_smooth()
egg.parent = rig; egg.parent_type = "BONE"; egg.parent_bone = "head"
bpy.context.view_layer.update()
egg.matrix_world = Matrix.Translation(_h0 + (_h1 - _h0) * P.get("et", 0.42) + Vector((0, P.get("ef", -0.02), 0)))
sub = human.modifiers.new("yumusak", "SUBSURF"); sub.levels = 1; sub.render_levels = 1

# ---------------- kas maskesi (dinlenme pozunda, kemik ağırlığı + konumdan) ----------------
mesh = human.data
vg = {g.index: g.name for g in human.vertex_groups}
def wmap(v): return {vg[g.group]: g.weight for g in v.groups}
def bonepos(n, tail=False): b = rig.data.bones[n]; return rig.matrix_world @ (b.tail_local if tail else b.head_local)
sh_z = bonepos("upperarm01.L").z           # omuz yüksekliği
lat_lo, lat_hi = bonepos("spine02").z - 0.08, sh_z - 0.03
lats = [0.0] * len(mesh.vertices); bic = [0.0] * len(mesh.vertices)
for v in mesh.vertices:
    co = human.matrix_world @ v.co; w = wmap(v)
    arm = sum(w.get(k + s, 0) for k in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "shoulder01") for s in (".L", ".R"))
    ax = abs(co.x)
    # sırt kanatları: gövde, sırt ve yan, kolun bağlandığı yerden bele doğru daralan üçgen
    if arm < 0.35 and lat_lo < co.z < lat_hi:
        t = (co.z - lat_lo) / (lat_hi - lat_lo)               # 0 bel … 1 koltuk altı
        inner = 0.045 + 0.02 * (1 - t); outer = 0.11 + 0.11 * t
        if inner < ax < outer + 0.04 and co.y > -0.07 + 0.07 * (1 - t):
            edge = min(1.0, (ax - inner) / 0.03, (outer + 0.04 - ax) / 0.03, (lat_hi - co.z) / 0.04, (co.z - lat_lo) / 0.06)
            lats[v.index] = max(0.0, edge)
    # pazu: üst kolun ön yüzü (dinlenme pozunda kol aşağıda; ön = -Y)
    ua = sum(w.get("upperarm0" + i + s, 0) for i in ("1", "2") for s in (".L", ".R"))
    if ua > 0.5:
        side = "L" if co.x > 0 else "R"
        a = bonepos("upperarm01." + side); b = bonepos("upperarm02." + side, tail=True)
        axis = (b - a).normalized(); rel = co - a; along = rel.dot(axis) / (b - a).length
        perp = rel - axis * rel.dot(axis)
        if 0.12 < along < 0.92 and perp.y < -0.012:
            bic[v.index] = min(1.0, (-perp.y - 0.012) / 0.02) * min(1.0, (along - 0.12) / 0.15, (0.92 - along) / 0.15)
# kenar yumuşatma (komşu ortalaması)
nbr = [[] for _ in mesh.vertices]
for e in mesh.edges: a, b = e.vertices; nbr[a].append(b); nbr[b].append(a)
for arr in (lats, bic):
    for _ in range(4):
        arr[:] = [0.5 * arr[i] + 0.5 * (sum(arr[j] for j in nbr[i]) / len(nbr[i]) if nbr[i] else arr[i]) for i in range(len(arr))]
for name, arr in (("kas_lat", lats), ("kas_pazu", bic)):
    at = mesh.attributes.new(name, "FLOAT", "POINT"); at.data.foreach_set("value", arr)

# ---------------- malzemeler ----------------
def principled(name, rgb, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat
    return m, b
skin, sb = principled("manken", (0.028, 0.029, 0.032), rough=0.55, coat=0.06)
nt = skin.node_tree
glow = nt.nodes.new("ShaderNodeValue"); glow.name = "parlama"; glow.outputs[0].default_value = 1.0
mixes = []
for an, k in (("kas_lat", 1.0), ("kas_pazu", 0.55)):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = an; a.attribute_type = "GEOMETRY"
    m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = k
    nt.links.new(a.outputs["Fac"], m.inputs[0]); mixes.append(m)
add = nt.nodes.new("ShaderNodeMath"); add.operation = "MAXIMUM"; add.use_clamp = True
nt.links.new(mixes[0].outputs[0], add.inputs[0]); nt.links.new(mixes[1].outputs[0], add.inputs[1])
g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "MULTIPLY"
nt.links.new(add.outputs[0], g2.inputs[0]); nt.links.new(glow.outputs[0], g2.inputs[1])
# parlayan yerde taban rengi de turkuaza kayar (Gemini'deki gibi yüzey "ışıyan kas" olur)
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs[6].default_value = (0.028, 0.029, 0.032, 1); mixc.inputs[7].default_value = (*ACC, 1)
nt.links.new(g2.outputs[0], mixc.inputs[0]); nt.links.new(mixc.outputs[2], sb.inputs["Base Color"])
sb.inputs["Emission Color"].default_value = (*ACC, 1)
es = nt.nodes.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = P.get("emit", 12.0)
nt.links.new(g2.outputs[0], es.inputs[0]); nt.links.new(es.outputs[0], sb.inputs["Emission Strength"])
human.data.materials.clear(); human.data.materials.append(skin); egg.data.materials.append(skin)
metal, _ = principled("metal", (0.55, 0.56, 0.58), rough=0.28, metal=1.0)
dark, _ = principled("koyu_metal", (0.03, 0.03, 0.035), rough=0.45, metal=0.6)
pad, _ = principled("minder", (0.02, 0.02, 0.022), rough=0.7)
grip, _ = principled("sap", (0.01, 0.01, 0.01), rough=0.8)

# ---------------- poz ----------------
DROP = 0.38          # oturunca kalça iner
SEAT_Z = 0.47
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
pb = rig.pose.bones
pb["root"].location = (0, 0, 0)
# root kemiğinin yerel eksenleri: dünya -Z yönüne indirmek için armature uzayında matris kur
def move_root(dz):
    r = pb["root"]; M = r.bone.matrix_local.copy(); M.translation = M.translation + Vector((0, 0, -dz)); r.matrix = M
move_root(DROP); bpy.context.view_layer.update()

def empty(name, loc):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.03; e.location = loc; sc.collection.objects.link(e); return e
def ik(bone, target, pole, chain, pole_angle=-90):
    c = pb[bone].constraints.new("IK"); c.target = target; c.pole_target = pole; c.chain_count = chain
    c.pole_angle = math.radians(pole_angle); return c
# bacaklar: uyluk yatay, baldır dik, ayak yerde
for s, x in ((".L", 0.15), (".R", -0.15)):
    ik("lowerleg02" + s, empty("ayak" + s, (x * 1.15, -0.47, 0.085)), empty("diz" + s, (x * 1.3, -1.6, 0.55)), 4, pole_angle=P.get("lpole", -90))
# gövde hafif geriye (15°) — bel kemiği etrafında
lean = Matrix.Rotation(math.radians(-14), 4, "X")   # +Y (sırt) yönüne yatma
for bn, f in (("spine05", 0.35), ("spine04", 0.35), ("spine03", 0.3)):
    p = pb[bn]; p.rotation_mode = "XYZ"
    # yerel X ekseni kabaca dünya X ile aynı yönde: işaret denemeyle doğrulandı (render'da gövde geriye yatıyor)
    p.rotation_euler = (math.radians(-14 * f * 1.0), 0, 0)
bpy.context.view_layer.update()
sh = (rig.matrix_world @ pb["upperarm01.L"].head)
# bar: en alt an göğsün üstünde
BAR_LO = Vector((0, sh.y - 0.20, sh.z - 0.13)); BAR_HI = Vector((0, sh.y - 0.06, sh.z + 0.56))
GRIP_X = 0.20
# Ters tutuş tanımı (dünya ekseninde): el (bilek → parmak kökü) yukarı ve hafif geriye; avuç içi kişiye (+Y) dönük.
# Bar avucun içinde: bilek = bar − el yönü × 7 cm − avuç yönü × 3 cm.
HAND_UP = Vector((0, P.get("hback", 0.15), 1)).normalized()
PALM = (Vector((0, 1, 0)) - HAND_UP * Vector((0, 1, 0)).dot(HAND_UP)).normalized()
def grip_wrist(bar_pt): return bar_pt - HAND_UP * P.get("hlen", 0.075) - PALM * P.get("hoff", 0.028)
hand_t = {s: empty("el" + s, grip_wrist(Vector((sg * GRIP_X, BAR_LO.y, BAR_LO.z)))) for s, sg in ((".L", 1), (".R", -1))}
for s, sg in ((".L", 1), (".R", -1)):
    ik("lowerarm02" + s, hand_t[s], empty("dirsek" + s, (sg * 0.55, sh.y + 0.45, sh.z - 0.55)), 4, pole_angle=P.get("pole", -90))
bpy.context.view_layer.update()
def frame(a, b):
    a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def orient_hand(s, sg):
    # parmak bükme ekseninden avuç yönü: parmak kemiğinin yerel +Z'si (pozitif X dönüşü parmağı oraya büker)
    w = pb["wrist" + s]; f3 = pb["finger3-1" + s]
    along = f3.head - w.head; palm = f3.matrix.to_3x3() @ Vector((0, 0, P.get("psign", -1.0)))
    R = frame(HAND_UP, PALM) @ frame(along, palm).inverted()
    h = w.head.copy()
    w.matrix = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Translation(-h) @ w.matrix
for s, sg in ((".L", 1), (".R", -1)):
    orient_hand(s, sg); bpy.context.view_layer.update()
    for f in range(1, 6):
        for j in range(1, 4):
            n = "finger%d-%d%s" % (f, j, s)
            if n in pb:
                pb[n].rotation_mode = "XYZ"
                ang = THUMB if f == 1 else CURL * (0.8, 1.15, 0.9)[j - 1]
                pb[n].rotation_euler = (math.radians(ang), 0, 0)
bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")

def hand_world(s):   # el ortası (bilek ile orta parmak kökü arası)
    pbn = rig.pose.bones
    return rig.matrix_world @ ((pbn["wrist" + s].head + pbn["finger3-1" + s].head) / 2)

# ---------------- alet ----------------
def cyl(name, a, b, r, mat, verts=24):
    a, b = Vector(a), Vector(b); dv = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=dv.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def box(name, loc, size, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name; o.scale = Vector(size) / 2
    bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new("bv", "BEVEL"); m.width = bevel; m.segments = 4
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
bar_c = BAR_LO.copy()
bar = cyl("bar", (-0.62, bar_c.y, bar_c.z), (0.62, bar_c.y, bar_c.z), 0.0125, metal)
for sg in (1, -1):   # uçları hafif aşağı kıvrık
    cyl("bar_uc", (sg * 0.62, bar_c.y, bar_c.z), (sg * 0.70, bar_c.y, bar_c.z - 0.05), 0.0125, metal)
    cyl("sap", (sg * 0.10, bar_c.y, bar_c.z), (sg * 0.32, bar_c.y, bar_c.z), 0.0155, grip)
PUL = Vector((0, BAR_LO.y - 0.02, 2.30))
cyl("kablo", (0, bar_c.y, bar_c.z + 0.02), PUL, 0.004, dark, 8)
cyl("kanca", (0, bar_c.y, bar_c.z), (0, bar_c.y, bar_c.z + 0.06), 0.008, metal, 12)
# çerçeve: önde dikmeler + üst kiriş + ağırlık kulesi
FY = -0.95
for x in (-0.32, 0.32): box("dikme", (x, FY, 1.2), (0.07, 0.07, 2.4), dark, 0.008)
box("ust", (0, -0.45, 2.36), (0.10, 1.1, 0.08), dark, 0.008)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.06, depth=0.04, location=PUL, rotation=(0, math.radians(90), 0)); bpy.context.object.data.materials.append(metal)
for i in range(10): box("plaka", (0, FY - 0.12, 0.08 + i * 0.045), (0.26, 0.14, 0.04), dark, 0.006)
# oturak ve diz minderleri
box("oturak", (0, -0.05, SEAT_Z - 0.04), (0.36, 0.42, 0.08), pad, 0.03)
box("oturak_ayak", (0, -0.25, (SEAT_Z - 0.08) / 2), (0.06, 0.06, SEAT_Z - 0.08), dark)
knee_z = 0.60
for sg in (1, -1): cyl("diz_minder", (sg * 0.03, -0.40, knee_z), (sg * 0.26, -0.40, knee_z), 0.055, pad, 32)
box("diz_kol", (0, -0.40, (knee_z) / 2 + 0.05), (0.05, 0.05, knee_z), dark)

# ---------------- ışık + kamera ----------------
def area(name, loc, rot, power, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.energy = power; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); return o
def aim(o, target):
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(target) - o.location).to_track_quat("-Z", "Y")
k = area("ana", (0.9, -1.0, 3.3), (0, 0, 0), P.get("key", 300), 0.9, (1.0, 0.97, 0.94)); aim(k, (0, 0, 1.0))
r = area("kenar", (-0.9, 1.8, 2.4), (0, 0, 0), 380, 0.8); aim(r, (0, 0, 1.1))
f = area("dolgu", (-2.0, -1.5, 1.2), (0, 0, 0), 25, 3.0, (0.85, 0.92, 1.0)); aim(f, (0, 0, 1.0))
cam_d = bpy.data.cameras.new("kamera"); cam_d.lens = 85 if not YAKIN else 135
cam = bpy.data.objects.new("kamera", cam_d); sc.collection.objects.link(cam); sc.camera = cam
if YAKIN:
    hc = (hand_world(".L") + hand_world(".R")) / 2
    off = Vector((1.6, -0.15, 0.2)) if "yakinyan" in ARGS else Vector((1.1, -1.4, 0.25))
    cam.location = hc + off; aim(cam, hc)
else:
    CAMS = {"on": ((2.8, -2.45, 1.75), (0, -0.12, 0.92)), "arka": ((2.6, 3.6, 2.0), (0, 0, 1.05)), "yan": ((4.6, -0.3, 1.4), (0, -0.2, 1.0))}
    cl, ct = CAMS[[a for a in ARGS if a in CAMS][0] if any(a in CAMS for a in ARGS) else "on"]
    cam.location = cl; aim(cam, ct)

# hale: kompozitörde parlama (Bloom)
try:   # Blender 5: sahne kompozitörü bir düğüm grubu; ayarlar giriş soketleri
    tree = bpy.data.node_groups.new("komp", "CompositorNodeTree"); sc.compositing_node_group = tree
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = tree.nodes.new("CompositorNodeRLayers"); out = tree.nodes.new("NodeGroupOutput")
    gl = tree.nodes.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"
    for nm, val in (("Threshold", P.get("thr", 1.0)), ("Size", P.get("gsize", 0.6)), ("Strength", P.get("gstr", 0.8))):
        gl.inputs[nm].default_value = val
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"]); tree.links.new(gl.outputs["Image"], out.inputs[0])
except Exception as e: print("komp", e)

os.makedirs(OUT, exist_ok=True)
if MODE == "kare":
    sc.frame_set(1)
    tag = "_".join(a for a in ARGS[1:] if a not in ("kare",)).replace("=", "").replace(".", "")
    sc.render.filepath = os.path.join(OUT, "kare_" + (tag or "on") + ".png")
    bpy.ops.render.render(write_still=True)
    print("YAZILDI", sc.render.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "sahne.blend"))
