"""Doku hesaplamak için deformasyondan önceki UV ve şema pozundaki konumlar."""
import bpy,sys,numpy as np
from pathlib import Path
kl=Path(__file__).resolve().parent
sys.path.insert(0,str(kl))
import heykel,ortak
b=bpy.data.objects['AYK_Govde'];r=b.parent
# Liflerin omuzla esnemesi i?in kal?b?, son hacim d?zeltmesinden ?nce ?rnekle.
heykel.govde(b,r,kalip=True)
ortak.dinlenme_pozu(r)
for s,k in [('L',1),('R',-1)]:
    ortak.dondur(r,'upperleg01.'+s,(0,1,0),2.5*k)
me=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
me.calc_loop_triangles()
co=np.array([v.co[:] for v in me.vertices],np.float32)
tv=np.array([t.vertices[:] for t in me.loop_triangles])
uv=np.array([l.uv[:] for l in me.uv_layers['Lif'].data],np.float32)
tuv=uv[np.array([t.loops[:] for t in me.loop_triangles])]
print(co.min(0),co.max(0),tuv.min((0,1)),tuv.max((0,1)))
np.savez(kl.parents[1]/'build/animasyon/sema/yuzey.npz',co=co,tv=tv,tuv=tuv)