# düz (ortografik) görünüşler: -- KLASÖR ÖNEK "ad:açı:kısım:cx:cz:boy,..." px   kısım: h hepsi, g gövde(kolsuz), l sol kol, b sol bacak
import bpy,numpy as np,sys,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; K=a[0]; on=a[1]; px=int(a[3]); orn=16; sc=bpy.context.scene; o=bpy.data.objects["AYK_Govde"]; o.shape_key_clear(); o.modifiers.remove(o.modifiers["Armature"]); o.modifiers["Detay"].render_levels=2
bas=bpy.data.objects["AYK_Bas"]; bas.modifiers.remove(bas.modifiers["Armature"]); bas.parent=None; bas0=bas.matrix_world.copy()
boy=px; a[0]=K+"/x.npz"; exec(open(K+"/gorunum5.py",encoding="utf-8").read())
d=np.load(K+"/kanon.npz"); V=d["V"]; V0_=V; PZ=__import__("os").environ.get("POZ"); V=np.load(K+"/"+PZ)["V"][-1] if PZ else V; kol=d["kol"]; bac=d["bac"]; o.data.vertices.foreach_set("co",V.astype("f").ravel()); o.data.update()
ze.hide_render=True; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; cam.data.type='ORTHO'
W_.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); W_.node_tree.nodes['Background'].inputs[1].default_value=.80
F=d["F"]; X=V0_[F].mean(1)[:,0]; kf=kol[F].mean(1); bf=bac[F].mean(1); import bmesh
def goster(k):
    gz={"h":np.zeros(len(F),bool),"g":kf>.55,"l":~((kf>.30)&(X>0)),"e":~((kf>.30)&(X>0)),"d":~((V0_[F].mean(1)[:,2]<1.02)&(X>.004)),"b":~((V0_[F].mean(1)[:,2]<1.02)&(X>.004))}[k]
    m=o.data.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(gz)[0]],context='FACES'); bm.to_mesh(m); bm.free(); bas.hide_render=k in "lbed"; return m
exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_kalip.py',encoding='utf-8').read()); exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_sekil.py',encoding='utf-8').read()); exec(open(sys.argv[sys.argv.index('--')-1].rsplit('/',1)[0]+'/bas_doku.py',encoding='utf-8').read())
asil=o.data
for t in a[2].split(","):
    ad,ac,k,cx,cz,boy=t.split(":"); ac,cx,cz,boy=map(float,(ac,cx,cz,boy)); o.data=asil; o.data=goster(k); r=math.radians(ac); yon=Vector((math.sin(r),-math.cos(r),0)); sag=Vector((math.cos(r),math.sin(r),0))
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
    h=sag*cx+Vector((0,-.02,cz)); cam.location=h+yon*5; cam.rotation_euler=(-yon).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=boy; isik('A',h+yon*3+Vector((0,0,1.2)),h,40,4.)
    sc.render.resolution_y=px; sc.render.resolution_x=int(px*2/3); sc.render.filepath=f"{K}/{on}_{ad}.png"; bpy.ops.render.render(write_still=True)
