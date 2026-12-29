"""blender -b --factory-startup -P ag.py -- duruslar.npz(V: k x n x 3 veya n x 3) dinlenme.npz(V) gv4.npz cikti_onek kat zalt zust kareler
Bölgeyi keser, Catmull-Clark ile sıklaştırır; dinlenme ve duruş için konum+normal yazar."""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]
D=np.load(a[2],allow_pickle=True); F=D["faces"]; W=D["W"]; B=[str(b) for b in D["bones"]]
R=np.load(a[1]); R=(R["V"] if "V" in R.files else R["co"]).astype(float)
kat=int(a[4]); za,zu=float(a[5]),float(a[6])
kol=W[:,[k for k,b in enumerate(B) if any(q in b for q in("arm","wrist","finger","metac"))]].sum(1)
al=(R[F][:,:,2].mean(1)>za)&(R[F][:,:,2].mean(1)<zu)&((kol[F].max(1)<.25)|(zu>2)); f=F[al]; u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,4)
def sik(V):
    me=bpy.data.meshes.new("m"); me.from_pydata(V[u].tolist(),[],f.tolist()); o=bpy.data.objects.new("o",me); bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new("s","SUBSURF"); m.levels=kat; m.subdivision_type="CATMULL_CLARK"; m.quality=3
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); P=np.empty(n*3,"f4"); e.vertices.foreach_get("co",P); N=np.empty(n*3,"f4"); e.vertex_normals.foreach_get("vector",N)
    q=np.empty(len(e.polygons)*4,"i4"); e.loops.foreach_get("vertex_index",q); bpy.data.objects.remove(o); return P.reshape(-1,3),N.reshape(-1,3),q.reshape(-1,4)
P,N,Q=sik(R); np.savez(a[3]+"_din.npz",P=P,N=N,Q=Q); print("ince",P.shape,Q.shape)
if a[0]!="-":
    V=np.load(a[0]); V=(V["V"] if "V" in V.files else V["co"]).astype(float); V=V[None] if V.ndim==2 else V
    for k in map(int,a[7].split(",")): P,N,_=sik(V[k]); np.savez(f"{a[3]}_{k}.npz",P=P,N=N)
