# Şema adım 3 (Blender): şema malzemesi (kas çizgileri, nabız gibi yanıp sönen turkuaz, parıltı), düz manken başı. Ortam: VURGU (json), EMIS, KAYIT
import bpy, os, sys, math
sys.path.insert(0, r"C:\Users\aykaraali\Desktop\Project AYK+\AYK-Plus-v12-yedek\scripts\animasyon")
import ortak
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "animasyon", "sema")
import json
VURGU = json.loads(os.environ.get("VURGU", '{"Göğüs": 1.0, "Omuz": 1.0, "Triceps": 0.6}'))
body = bpy.data.objects["AYK_Govde"]
def img(ad, closest=False):
    im = bpy.data.images.load(os.path.join(D, ad), check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    return im
m = bpy.data.materials.new("AYK_Sema"); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
def nd(t, x, y, **kw):
    n = N.new(t); n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
out = nd("ShaderNodeOutputMaterial", 1400, 0)
bsdf = nd("ShaderNodeBsdfPrincipled", 1100, 0)
uv = nd("ShaderNodeUVMap", -1200, 0); uv.uv_map = "UVMap"
t_y = nd("ShaderNodeTexImage", -900, 300); t_y.image = img("tx_yukseklik.png")
t_o = nd("ShaderNodeTexImage", -900, 0); t_o.image = img("tx_oluk.png")
t_k = nd("ShaderNodeTexImage", -900, -300); t_k.image = img("tx_kas.png"); t_k.interpolation = "Closest"
for t in (t_y, t_o, t_k): L.new(uv.outputs[0], t.inputs[0])
# kas no = round(v*255/17)
mul = nd("ShaderNodeMath", -600, -300, operation="MULTIPLY"); mul.inputs[1].default_value = 255 / 17
L.new(t_k.outputs[0], mul.inputs[0])
rnd = nd("ShaderNodeMath", -450, -300, operation="ROUND"); L.new(mul.outputs[0], rnd.inputs[0])
toplam = None; y = -300
for ad, w in VURGU.items():
    idx = ortak.MUSCLES.index(ad) + 2
    c = nd("ShaderNodeMath", -300, y, operation="COMPARE"); c.inputs[1].default_value = idx; c.inputs[2].default_value = 0.1
    L.new(rnd.outputs[0], c.inputs[0])
    s = nd("ShaderNodeMath", -150, y, operation="MULTIPLY"); s.inputs[1].default_value = w; L.new(c.outputs[0], s.inputs[0])
    if toplam is None: toplam = s
    else:
        a = nd("ShaderNodeMath", 0, y, operation="ADD"); L.new(toplam.outputs[0], a.inputs[0]); L.new(s.outputs[0], a.inputs[1]); toplam = a
    y -= 150
nabiz = nd("ShaderNodeValue", 0, -700); nabiz.name = "Nabiz"; nabiz.outputs[0].default_value = 1.0
dr = nabiz.outputs[0].driver_add("default_value").driver
dr.type = "SCRIPTED"; dr.expression = "0.3 + 0.7 * (0.5 + 0.5 * sin(frame * 6.2832 / 24))"
vur = nd("ShaderNodeMath", 150, -400, operation="MULTIPLY"); L.new(toplam.outputs[0], vur.inputs[0]); L.new(nabiz.outputs[0], vur.inputs[1])
# oluk karartma
oluk_ters = nd("ShaderNodeMath", -600, 0, operation="SUBTRACT"); oluk_ters.inputs[0].default_value = 1.0; L.new(t_o.outputs[0], oluk_ters.inputs[1])
gri = nd("ShaderNodeMix", 300, 150); gri.data_type = "RGBA"
gri.inputs["A"].default_value = (0.004, 0.004, 0.005, 1)
gri.inputs["B"].default_value = tuple(ortak.hex_lin(os.environ.get("GRI", "#33363D")))[:3] + (1,)
L.new(oluk_ters.outputs[0], gri.inputs["Factor"])
tq = tuple(ortak.hex_lin(os.environ.get("TQ", "#0FB3A5")))[:3] + (1,)
tq_e = tuple(ortak.hex_lin("#1FD1C1"))[:3] + (1,)
renk = nd("ShaderNodeMix", 600, 150); renk.data_type = "RGBA"
L.new(gri.outputs["Result"], renk.inputs["A"]); renk.inputs["B"].default_value = tq
fmix = nd("ShaderNodeMath", 450, -100, operation="MULTIPLY"); L.new(vur.outputs[0], fmix.inputs[0]); L.new(oluk_ters.outputs[0], fmix.inputs[1])
L.new(fmix.outputs[0], renk.inputs["Factor"])
L.new(renk.outputs["Result"], bsdf.inputs["Base Color"])
bsdf.inputs["Emission Color"].default_value = tq_e
em = nd("ShaderNodeMath", 800, -200, operation="MULTIPLY"); em.inputs[1].default_value = float(os.environ.get("EMIS", "0.7")); L.new(fmix.outputs[0], em.inputs[0])
L.new(em.outputs[0], bsdf.inputs["Emission Strength"])
bsdf.inputs["Roughness"].default_value = float(os.environ.get("PURUZ", "0.5"))
bsdf.inputs["Coat Weight"].default_value = 0.1; bsdf.inputs["Coat Roughness"].default_value = 0.25
bump = nd("ShaderNodeBump", 800, 300); bump.inputs["Strength"].default_value = float(os.environ.get("BUMP", "0.35")); bump.inputs["Distance"].default_value = 0.006
L.new(t_y.outputs[0], bump.inputs["Height"]); L.new(bump.outputs[0], bsdf.inputs["Normal"])
L.new(bsdf.outputs[0], out.inputs[0])
body.data.materials.clear(); body.data.materials.append(m)
sc = bpy.context.scene
# baş: şemadaki gibi yüzsüz yumurta manken başı (hacmi koruyan yumuşatma)
yuz = [vg.index for vg in body.vertex_groups if vg.name in ("head", "jaw") or any(vg.name.startswith(p) for p in ("special", "oris", "tongue", "levator", "orbicularis", "temporalis", "oculi", "risorius", "eye"))]
vg = body.vertex_groups.new(name="BasYumusat")
for v in body.data.vertices:
    w = sum(g.weight for g in v.groups if g.group in yuz)
    yz = sum(g.weight for g in v.groups if g.group in yuz and body.vertex_groups[g.group].name not in ("head", "jaw") and g.weight > 0.3)
    if yz > 0.01: w = 1.0
    if w > 0.01: vg.add([v.index], min(1.0, w) ** 3, "REPLACE")
# yumurta: baş noktalarına (dinlenme konumu) oturan elipsoid; noktalar Shrinkwrap ile üstüne çekilir
import numpy as _np
from mathutils import Vector as _V
bas_idx = [v.index for v in body.data.vertices if any(g.group in yuz and g.weight > 0.5 for g in v.groups)]
_acik = {mo.name: mo.show_viewport for mo in body.modifiers}
for mo in body.modifiers: mo.show_viewport = False
_dg = bpy.context.evaluated_depsgraph_get(); _ev = body.evaluated_get(_dg); _me = _ev.to_mesh()
print("SHAPEKEYS", bool(body.data.shape_keys), len(_me.vertices), len(body.data.vertices))
pts = _np.array([tuple(_me.vertices[k].co) for k in bas_idx]); _ev.to_mesh_clear()
for mo in body.modifiers: mo.show_viewport = _acik[mo.name]
zmax = pts[:, 2].max(); zmin = _np.percentile(pts[:, 2], 3)
lo = _np.percentile(pts, 4, axis=0); hi = _np.percentile(pts, 96, axis=0)
mrk = (lo + hi) / 2; yar = (hi - lo) / 2
mrk[2] = (zmax + zmin) / 2 + 0.005; yar[2] = (zmax - zmin) / 2
yar[0] *= float(os.environ.get("BASEN", "1.05")); yar[1] *= 1.05; yar[2] *= float(os.environ.get("BASBOY", "0.93")); mrk[2] += 0.006
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
yum = bpy.context.active_object; yum.name = "BasYumurta"
yum.scale = tuple(yar); yum.location = body.matrix_world @ _V(tuple(mrk))
yum.hide_render = True; print("MW", body.matrix_world, body.parent)
bpy.context.view_layer.objects.active = body
sm = body.modifiers.new("BasDuz", "SHRINKWRAP"); sm.target = yum; sm.wrap_method = "NEAREST_SURFACEPOINT"; sm.vertex_group = "BasYumusat"
sm2 = body.modifiers.new("BasPurus", "SMOOTH"); sm2.factor = 0.8; sm2.iterations = 12; sm2.vertex_group = "BasYumusat"
print("YUMURTA", mrk, yar)
# kalıplı kaslar: alt bölme + yükseklik haritasıyla gerçek kabartma (iskeletten ÖNCE)
for mo in list(body.modifiers):
    if mo.type == "SUBSURF": body.modifiers.remove(mo)
ac = body.modifiers.new("Detay", "SUBSURF"); ac.levels = ac.render_levels = int(os.environ.get("ALT", "2"))
tx = bpy.data.textures.new("KasYukseklik", "IMAGE"); tx.image = img("tx_yukseklik.png"); tx.extension = "EXTEND"
dp = body.modifiers.new("Kabartma", "DISPLACE"); dp.texture = tx; dp.texture_coords = "UV"; dp.uv_layer = "UVMap"
dp.strength = float(os.environ.get("KABAR", "0.014")); dp.mid_level = float(os.environ.get("ORTA", "0.75"))
sira = ["Hide helpers", "BasDuz", "BasPurus", "Detay", "Kabartma", "Armature"]
with bpy.context.temp_override(object=body):
    for k, ad in enumerate(sira):
        bpy.ops.object.modifier_move_to_index(modifier=ad, index=k)
print("MODS", [m.name for m in body.modifiers])
for ad, guc in (("KenarSag", 220), ("KenarSol", 160)):
    L_ = bpy.data.objects[ad].data; L_.energy = guc; L_.color = (0.75, 1.0, 0.96)
# parıltı (kompozitör)
try:
    ct = bpy.data.node_groups.new("Parilti", "CompositorNodeTree")
    sc.compositing_node_group = ct
    gi = ct.nodes.new("CompositorNodeRLayers")
    gl = ct.nodes.new("CompositorNodeGlare")
    go = ct.nodes.new("NodeGroupOutput"); ct.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    for k, val in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.2), ("Strength", 0.45), ("Size", 0.55)):
        if k in gl.inputs:
            gl.inputs[k].default_value = val
    ct.links.new(gi.outputs["Image"], gl.inputs["Image"]); ct.links.new(gl.outputs["Image"], go.inputs[0])
    print("GLARE OK", [i.name for i in gl.inputs])
except Exception as ex:
    print("GLARE YOK", ex)
sc.view_settings.look = os.environ.get("LOOK", "AgX - Punchy")
for aci, ad in ((0, "on"), (35, "capraz"), (90, "yan"), (180, "arka")):
    ortak.kamera(aci)
    sc.render.filepath = os.path.join(D, f"r_{ad}.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, os.environ.get("KAYIT", "sema_deneme.blend")))
print("OK")
