"""Blender -b --factory-startup -P ara_ag.py. Çizim yapmaz."""
import bpy, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
D=np.load(root/'B_din.npz')
F=np.load(root/'kontrol/iskelet.npz')['faces']
Q=D['Q']
def subdiv(V):
    mesh=bpy.data.meshes.new('deri')
    mesh.from_pydata(V.tolist(),[],F.tolist())
    obj=bpy.data.objects.new('deri',mesh)
    bpy.context.scene.collection.objects.link(obj)
    sub=obj.modifiers.new('yuzey','SUBSURF')
    sub.levels=4
    sub.quality=3
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ev.to_mesh()
    q=np.empty_like(Q)
    m.loops.foreach_get('vertex_index',q.ravel())
    assert np.array_equal(q,Q)
    P=np.empty((len(m.vertices),3),'f4')
    N=np.empty_like(P)
    m.vertices.foreach_get('co',P.ravel())
    m.vertex_normals.foreach_get('vector',N.ravel())
    ev.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    return P,N
X=np.load(root/'kontrol/deri.npz')
base=subdiv(X['V0'])[0]
diff=np.abs(base-np.load(root/'D_0.npz')['P']).max()
print('D_0 fark',diff,flush=True)
assert diff<.00001
for k,V in enumerate(X['V'],1):
    P,N=subdiv(V)
    np.savez(root/f'kontrol/yogun{k}.npz',P=P,N=N)
