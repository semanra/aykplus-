# modeli (alt bölme 1 uygulanmış, dinlenme duruşu) + iskelet + ağırlıkları dışa ver
import bpy,numpy as np,sys,json
out=sys.argv[-1]
o=bpy.data.objects["AYK_Govde"]; rig=bpy.data.objects["AYK_Iskelet"]
for k in o.data.shape_keys.key_blocks:
    print("X>",k.name, max((k.data[i].co-o.data.shape_keys.key_blocks[0].data[i].co).length for i in range(len(k.data))))
me=o.data; n=len(me.vertices)
co=np.empty(n*3,'f'); o.data.shape_keys.key_blocks[0].data.foreach_get('co',co)
bones=[b.name for b in rig.data.bones]; bi={b:i for i,b in enumerate(bones)}
W=np.zeros((n,len(bones)),'f')
gn={g.index:g.name for g in o.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        b=bi.get(gn[g.group])
        if b is not None: W[v.index,b]=g.weight
print("X> ağırlıksız",(W.sum(1)<1e-4).sum(),"min/max",W.sum(1).min(),W.sum(1).max())
faces=[list(p.vertices) for p in me.polygons]
import collections; print("X> yüz",collections.Counter(map(len,faces)))
ed=collections.Counter()
for f in faces:
    for a,b in zip(f,f[1:]+f[:1]): ed[(min(a,b),max(a,b))]+=1
print("X> açık kenar",sum(c==1 for c in ed.values()))
b=co.reshape(-1,3); be=[(min(a),0) for a in ()]
sinir=np.unique([v for e,c in ed.items() if c==1 for v in e]); 
if len(sinir): print("X> açık yer z",b[sinir].min(0),b[sinir].max(0))
print("X> matris",o.matrix_world,rig.matrix_world)
np.savez(out,co=b,W=W,faces=np.array([f+[-1]*(4-len(f)) for f in faces]),bones=bones,head=np.array([rig.data.bones[x].head_local for x in bones]),tail=np.array([rig.data.bones[x].tail_local for x in bones]))
