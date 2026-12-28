# Figürü dolgunlaştırır (sporcu yapısı): her nokta bağlı olduğu kemiğin ekseninden dışarı büyür, kas araları korunur. Baş eski figürden.
import bpy,sys,json,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; J=json.load(open(A[0]+"/human-muscle-rig.json",encoding="utf-8"))
P={j["name"]:np.array([j["position"][0],-j["position"][2],j["position"][1]]) for j in J["joints"]}
me=bpy.data.objects["human-muscle-rig"]; n=len(me.data.vertices); V=np.empty(n*3); me.data.vertices.foreach_get("co",V); V=V.reshape(-1,3)
g=[x.name for x in me.vertex_groups]; W=np.zeros((n,len(g)),"f")
for v in me.data.vertices:
    for e in v.groups: W[v.index,e.group]=e.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-6)
OUT=np.zeros_like(V)
def parca(isim,a,b,yan,on,t=(1,1)):
    """isim: grup seçici; a-b eksen; yan/on: x ve y yönünde büyütme; t: başta ve sonda büyütmenin payı"""
    w=W[:,[i for i,q in enumerate(g) if isim(q)]].sum(1)
    if not w.any(): print("yok",a); return
    ax=b-a; L=np.linalg.norm(ax); u=ax/L; s=((V-a)@u)/L; c=a+np.clip(s,0,1)[:,None]*ax; r=V-c; r-=(r@u)[:,None]*u
    pay=t[0]+(t[1]-t[0])*np.clip(s,0,1); OUT[:]+=(w*pay)[:,None]*r*np.array([yan,on,(yan+on)/2])
for s in "rl":
    q=lambda *k:(lambda x:x.endswith("_"+s) and any(x.startswith(i) for i in k))
    parca(q("upper_arm","biceps_arm","triceps_arm","coracobrachialis_arm"),P["upper_arm_"+s],P["forearm_"+s],.34,.34,(1,.75)); parca(q("forearm","radius"),P["forearm_"+s],P["hand_"+s],.24,.24,(1,.8))
    parca(q("thigh"),P["thigh_"+s],P["shin_"+s],.20,.24,(1,.45)); parca(q("shin"),P["shin_"+s],P["foot_"+s],.20,.22,(1,.55))
    parca(q("shoulder","girdle","acromion","clavicle","scapula","coracoid","blade","triceps_blade","trapezius","pectoral","latissimus_arm","teres_major_arm"),P["spine_05"],P["neck_01"],.05,.16)
    parca(q("hand"),P["forearm_"+s],P["hand_"+s],.10,.30); 
    for p in ("thumb","index","middle","ring","little"):
        for k in (1,2,3):
            a,b=f"{p}_0{k}_{s}",f"{p}_0{k+1}_{s}"
            if a in P: e=P[b] if b in P else P[a]+(P[a]-P[f"{p}_0{k-1}_{s}"])*.8; parca(q(f"{p}_0{k}"),P[a],e,.55,.55)
for k,(x,y) in {"pelvis":(.03,.12),"spine_01":(.02,.04),"spine_02":(.03,.05),"spine_03":(.05,.10),"spine_04":(.07,.18),"spine_05":(.07,.20)}.items(): parca(lambda q,k=k:q==k,P["pelvis"],P["neck_01"],x,y)
parca(lambda q:q in("neck_01","neck_02"),P["neck_01"],P["head"],.24,.22)
V2=V+OUT; me.data.vertices.foreach_set("co",V2.astype("f").ravel()); me.data.update()

from mathutils import kdtree
D=me.data; hucre=np.zeros(n,int); uv=np.empty(len(D.loops)*2,"f"); D.uv_layers[0].data.foreach_get("uv",uv); lv=np.empty(len(D.loops),int); D.loops.foreach_get("vertex_index",lv); hucre[lv]=(uv[::2]*512).astype(int)
mat=np.zeros(n,int); pm=np.empty(len(D.polygons),int); D.polygons.foreach_get("material_index",pm); lt=np.empty(len(D.polygons),int); D.polygons.foreach_get("loop_total",lt); mat[lv]=np.repeat(pm,lt)
AD=[m.name.split(".")[0] for m in D.materials]
# lif yönü: her kasın kendi uzun ekseni (ref.z = lif boyunca)
ref=V2.copy()
for c in np.unique(hucre):
    k=np.where(hucre==c)[0]
    if len(k)<12: continue
    m=V2[k].mean(0); u,sv,vt=np.linalg.svd(V2[k]-m,full_matrices=False); ref[k]=np.c_[(V2[k]-m)@vt[2],(V2[k]-m)@vt[1],(V2[k]-m)@vt[0]]+c*.37
at=D.attributes.new("ref","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",ref.astype("f").ravel())
# yumurta baş silinir; eller ve ayaklar ince deriyle kaplanır
kab=AD.index("shell"); basv=np.where((mat==kab)&(V2[:,2]>1.4))[0]; print("bas",V2[basv].min(0),V2[basv].max(0))
import bmesh
def deri(ad,isim,esik,pay,vox,kesim):
    ag=W[:,[i for i,q in enumerate(g) if isim(q)]].sum(1); sec=(ag>esik)&(mat!=AD.index("connective"))
    bm=bmesh.new(); bm.from_mesh(D); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not sec[v.index]],context="VERTS")
    bm.normal_update(); [setattr(v,"co",v.co+v.normal*pay) for v in bm.verts]
    dm=bpy.data.meshes.new(ad); bm.to_mesh(dm); bm.free(); dm.materials.clear(); o=bpy.data.objects.new(ad,dm); bpy.context.scene.collection.objects.link(o)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o
    m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=vox; m.use_smooth_shade=True; m=o.modifiers.new("s","SMOOTH"); m.iterations=6; m.factor=.5
    bpy.ops.object.convert(target="MESH"); dm=o.data; o.vertex_groups.clear()
    kd=kdtree.KDTree(int(sec.sum())); idx=np.where(sec)[0]; [kd.insert(V2[i],int(i)) for i in idx]; kd.balance()
    vg={}; 
    for v in dm.vertices:
        yk=kd.find_n(v.co,6); w=np.zeros(len(g)); 
        for c,i,d in yk: w+=W[i]/(d+.0008)
        w/=w.sum()
        for j in np.where(w>.02)[0]:
            if j not in vg: vg[j]=o.vertex_groups.new(name=g[j])
            vg[j].add([v.index],float(w[j]),"REPLACE")
    a2=dm.attributes.new("ref","FLOAT_VECTOR","POINT"); X=np.empty(len(dm.vertices)*3,"f"); dm.vertices.foreach_get("co",X); a2.data.foreach_set("vector",X)
    o.parent=me.parent; o.matrix_world=me.matrix_world.copy(); am=o.modifiers.new("Armature","ARMATURE"); am.object=bpy.data.objects["Armature"]; mt=bpy.data.materials.new("deri"); dm.materials.append(mt); print(ad,len(dm.vertices))
for s_ in "rl":
    deri("el_"+s_,lambda q:q.endswith("_"+s_) and q.startswith(("hand","thumb","index","middle","ring","little")),.35,.0022,.0022,None)
    deri("ayak_"+s_,lambda q:q.endswith("_"+s_) and q.startswith(("foot","toes")),.45,.0035,.0028,None)
hw=W[:,g.index("head")]; kas=AD.index("muscles"); at_=np.where((hw>.5)&(mat!=kas)|(hw>.5)&(mat==kas)&(V2[:,2]>1.50)&(V2[:,1]<-.10))[0]; basv=np.union1d(basv,at_)   # kafatası, çene, yüz
bm=bmesh.new(); bm.from_mesh(D); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in basv],context="VERTS"); bm.to_mesh(D); bm.free()
with bpy.data.libraries.load(A[1],link=False) as (s0,d0): d0.objects=["AYK_Bas"]
b=bpy.data.objects["AYK_Bas"]; bpy.context.scene.collection.objects.link(b); [b.modifiers.remove(m) for m in list(b.modifiers) if m.type=="ARMATURE"]; b.data.materials.clear(); b.data.materials.append(bpy.data.materials.new("bas"))
X=np.empty(len(b.data.vertices)*3,"f"); b.data.vertices.foreach_get("co",X)
bpy.ops.wm.save_as_mainfile(filepath=A[2])
