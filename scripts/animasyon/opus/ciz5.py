# deforme deriyi modele koy, seçilen kare(ler)i çiz:  -- veri.npz pozdosyası çıktı_öneki "k1,k2" kamera(derece,yükseklik) boyut örnek
import bpy,numpy as np,sys,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; d=np.load(a[0]); pz=np.load(a[1]); on=a[2]; ks=[int(x) for x in a[3].split(",")]; acilar=[tuple(float(y) for y in x.split(":")) for x in a[4].split(",")]; boy=int(a[5]); orn=int(a[6])
sc=bpy.context.scene; o=bpy.data.objects["AYK_Govde"]; rig=bpy.data.objects["AYK_Iskelet"]
o.shape_key_clear(); o.modifiers.remove(o.modifiers["Armature"]); o.modifiers["Detay"].render_levels=int(__import__("os").environ.get("SEV","3"))
bones=[b.name for b in rig.data.bones]; hi=bones.index("head")
bas=bpy.data.objects["AYK_Bas"]; bas.modifiers.remove(bas.modifiers["Armature"]); bas.parent=None; bas0=bas.matrix_world.copy()
exec(open(sys.argv[sys.argv.index("--")-1].rsplit("/",1)[0]+"/gorunum5.py",encoding="utf-8").read())
exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_kalip.py',encoding='utf-8').read()); exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_sekil.py',encoding='utf-8').read()); exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_doku.py',encoding='utf-8').read())
DM=bpy.data.materials.new('Derinlik'); DM.use_nodes=True; nt=DM.node_tree; cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=3.; mr.inputs[2].default_value=7.; em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(cd.outputs['View Z Depth'],mr.inputs[0]); nt.links.new(mr.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
VL=bpy.context.view_layer; IS=sc.render.image_settings
def kip(m):   # 0 güzel resim, 1 kas maskesi, 2 derinlik
    sc.render.use_compositing=m==0
    ze.hide_render=m>0; sc.render.film_transparent=m>0; sc.view_settings.view_transform='Raw' if m else 'Standard'; sc.cycles.samples=(orn,16,1)[m]; sc.cycles.use_denoising=m==0; VL.material_override=DM if m==2 else None
    [setattr(x.inputs[0],'default_value',1. if m==1 else 0.) for x in MODLAR]; IS.color_mode='RGBA' if m==1 else ('BW' if m==2 else 'RGB'); IS.color_depth='16' if m==2 else '8'
for k in ks:
    o.data.vertices.foreach_set("co",d["V"][k].astype("f").ravel()); o.data.update()
    bas.matrix_world=Matrix.Translation(Vector(d["BK"][k].tolist()) if "BK" in d else Vector((0,0,0)))@Matrix(pz["M"][k][hi].tolist())@bas0
    for ac in acilar:
        kamera(*ac); y_=f"{on}_{k:02d}_{int(ac[0])}"
        for m,ek in((0,""),(1,"_a"),(2,"_d")): kip(m); sc.render.filepath=y_+ek+".png"; bpy.ops.render.render(write_still=True)
