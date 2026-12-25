# deforme deriyi modele koy, seçilen kare(ler)i çiz:  -- veri.npz pozdosyası çıktı_öneki "k1,k2" kamera(derece,yükseklik) boyut örnek
import bpy,numpy as np,sys,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; d=np.load(a[0]); pz=np.load(a[1]); on=a[2]; ks=[int(x) for x in a[3].split(",")]; acilar=[tuple(float(y) for y in x.split(":")) for x in a[4].split(",")]; boy=int(a[5]); orn=int(a[6])
sc=bpy.context.scene; o=bpy.data.objects["AYK_Govde"]; rig=bpy.data.objects["AYK_Iskelet"]
o.shape_key_clear(); o.modifiers.remove(o.modifiers["Armature"]); o.modifiers["Detay"].render_levels=3
bones=[b.name for b in rig.data.bones]; hi=bones.index("head")
bas=bpy.data.objects["AYK_Bas"]; bas.modifiers.remove(bas.modifiers["Armature"]); bas.parent=None; bas0=bas.matrix_world.copy()
exec(open(sys.argv[sys.argv.index("--")-1].rsplit("/",1)[0]+"/gorunum2.py",encoding="utf-8").read())
for k in ks:
    o.data.vertices.foreach_set("co",d["V"][k].astype("f").ravel()); o.data.update()
    bas.matrix_world=Matrix(pz["M"][k][hi].tolist())@bas0
    for ac in acilar:
        kamera(*ac); sc.render.filepath=f"{on}_{k:02d}_{int(ac[0])}.png"; bpy.ops.render.render(write_still=True)
