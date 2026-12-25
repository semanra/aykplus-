# deforme deriyi modele koy, seçilen kare(ler)i çiz:  -- veri.npz pozdosyası çıktı_öneki "k1,k2" kamera(derece,yükseklik) boyut örnek
import bpy,numpy as np,sys,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; d=np.load(a[0]); pz=np.load(a[1]); on=a[2]; ks=[int(x) for x in a[3].split(",")]; acilar=[tuple(float(y) for y in x.split(":")) for x in a[4].split(",")]; boy=int(a[5]); orn=int(a[6])
sc=bpy.context.scene; o=bpy.data.objects["AYK_Govde"]; rig=bpy.data.objects["AYK_Iskelet"]
o.shape_key_clear(); o.modifiers.remove(o.modifiers["Armature"]); o.modifiers["Detay"].render_levels=int(__import__("os").environ.get("SEV","3"))
bones=[b.name for b in rig.data.bones]; hi=bones.index("head")
bas=bpy.data.objects["AYK_Bas"]; bas.modifiers.remove(bas.modifiers["Armature"]); bas.parent=None; bas0=bas.matrix_world.copy()
exec(open(sys.argv[sys.argv.index("--")-1].rsplit("/",1)[0]+"/gorunum3.py",encoding="utf-8").read())
import bmesh
bm=bmesh.new(); bm.from_mesh(bas.data); bm.verts.ensure_lookup_table(); X_=[bas0@v.co for v in bm.verts]
gor=set()
for v in bm.verts:   # kulak parçaları
    if v.index in gor: continue
    st=[v]; ad_=[v]; gor.add(v.index)
    while st:
        q=st.pop()
        for e_ in q.link_edges:
            r_=e_.other_vert(q)
            if r_.index not in gor: gor.add(r_.index); st.append(r_); ad_.append(r_)
    if len(ad_)<5000: kul=globals().setdefault('kul',[]); kul.extend(ad_)
ters=bas0.inverted(); sm_=lambda a_,c_,x_:(lambda t:t*t*(3-2*t))(min(1,max(0,(x_-a_)/(c_-a_))))
for v in bm.verts:   # kafa altı boyuna yumuşak insin
    p_=bas0@v.co; w_=1-sm_(1.662,1.755,p_.z); ar=sm_(-.02,.03,p_.y); p_.y-=.017*w_*ar; p_.x*=1-.05*w_*ar; p_.z+=.004*w_*ar; v.co=ters@p_
bmesh.ops.delete(bm,geom=kul,context='VERTS'); bm.to_mesh(bas.data); bm.free()
for k in ks:
    o.data.vertices.foreach_set("co",d["V"][k].astype("f").ravel()); o.data.update()
    bas.matrix_world=Matrix(pz["M"][k][hi].tolist())@bas0
    for ac in acilar:
        kamera(*ac); sc.render.filepath=f"{on}_{k:02d}_{int(ac[0])}.png"; bpy.ops.render.render(write_still=True); ze.hide_render=True; sc.render.film_transparent=True; sc.cycles.samples=6; sc.cycles.use_denoising=False; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=sc.render.filepath[:-4]+'_a.png'; bpy.ops.render.render(write_still=True); ze.hide_render=False; sc.render.film_transparent=False; sc.cycles.samples=orn; sc.cycles.use_denoising=True; sc.render.image_settings.color_mode='RGB'
