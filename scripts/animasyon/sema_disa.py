# Şema adım 1 (Blender): gövdeyi şema pozunda dışa aktarır (govde.npz) + ön/arka silüet. Çalıştır: blender --background build/animasyon/karakter.blend --python scripts/animasyon/sema_disa.py
import bpy, os, sys, math, numpy as np
sys.path.insert(0, r"C:\Users\aykaraali\Desktop\Project AYK+\AYK-Plus-v12-yedek\scripts\animasyon")
import ortak

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "animasyon", "sema")
TETA = float(os.environ.get("BACAK", "2.5"))
body = bpy.data.objects["AYK_Govde"]; rig = bpy.data.objects["AYK_Iskelet"]
ortak.dinlenme_pozu(rig)
for s, sx in (("L", 1), ("R", -1)):
    ortak.dondur(rig, "upperleg01." + s, (0, 1, 0), TETA * sx)
    ortak.dondur(rig, "foot." + s, (0, 1, 0), -TETA * sx)
body.modifiers["Yumusat"].show_viewport = False
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg); me = ev.to_mesh()
me.calc_loop_triangles()
n = len(me.vertices)
co = np.zeros(n*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1,3)
M = np.array(body.matrix_world, np.float32); co = co @ M[:3,:3].T + M[:3,3]
nor = np.zeros(n*3, np.float32); me.vertices.foreach_get("normal", nor); nor = nor.reshape(-1,3) @ M[:3,:3].T
nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-9
nt = len(me.loop_triangles)
tv = np.zeros(nt*3, np.int32); me.loop_triangles.foreach_get("vertices", tv)
tl = np.zeros(nt*3, np.int32); me.loop_triangles.foreach_get("loops", tl)
uv = np.zeros(len(me.loops)*2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1,2)
kas = np.array([d.value for d in body.data.attributes["kas_no"].data], np.int32)
np.savez(os.path.join(OUT, "govde.npz"), co=co, nor=nor, tv=tv.reshape(-1,3), tuv=uv[tl].reshape(-1,3,2), kas=kas)
ev.to_mesh_clear()
# silüetler (düz beyaz, ortografik)
m = bpy.data.materials.new("Silu"); m.use_nodes = True
t = m.node_tree; t.nodes.clear()
e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0])
body.data.materials.clear(); body.data.materials.append(m)
for ob in bpy.data.objects:
    if ob.type == 'LIGHT': ob.hide_render = True
sc = bpy.context.scene; cam = sc.camera
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0
sc.render.resolution_x = sc.render.resolution_y = 1000
sc.view_settings.view_transform = 'Standard'
sc.eevee.taa_render_samples = 1
for ad, aci in (("on", 0), ("arka", 180)):
    a = math.radians(aci)
    cam.location = (10*math.sin(a), -10*math.cos(a), 0.95); cam.rotation_euler = (math.pi/2, 0, a)
    sc.render.filepath = os.path.join(OUT, f"silu_{ad}.png"); bpy.ops.render.render(write_still=True)
print("OK", n, nt)
