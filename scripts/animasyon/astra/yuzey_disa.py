"""UV pişirme için son dinlenme pozundaki alt bölünmüş ağı dışa aktar."""
import bpy,sys,numpy as np
from pathlib import Path
kl=Path(__file__).resolve().parent
sys.path.insert(0,str(kl))
import heykel,silu_oturt as so
so.hazirla()
b=bpy.data.objects['AYK_Govde']
heykel.govde(b,b.parent)
sub=b.modifiers.new('Örnek','SUBSURF')
sub.levels=1
b.modifiers.move(1,0)
P,E=so.al(b)
me=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
me.calc_loop_triangles()
n=np.array([v.normal[:] for v in me.vertices],np.float32)
tv=np.array([t.vertices[:] for t in me.loop_triangles],np.int32)
uv=np.array([l.uv[:] for l in me.uv_layers['Lif'].data],np.float32)
tuv=uv[np.array([t.loops[:] for t in me.loop_triangles])]
np.savez(so.T/'poz.npz',co=np.column_stack((P,n)).astype('f'),tv=tv,tuv=tuv)
np.save(so.T/'kesit.npy',so.sinir(P,E))
