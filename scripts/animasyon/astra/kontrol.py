"""Anahtarlanmış sahnede iki kol, eller, diz ve kalça temaslarını tara."""
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
b=bpy.data.objects['AYK_Govde']
s=bpy.context.scene
def al():
    me=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    P=np.empty(3*len(me.vertices),'f')
    me.vertices.foreach_get('co',P)
    return me,P.reshape(-1,3)*1000
def tara(seviye,kareler):
    b.modifiers[0].levels=seviye
    s.frame_set(0)
    me,R=al()
    if len(me.vertices)==0:raise ValueError('Yüzey boş')
    me.calc_loop_triangles()
    a=np.empty(3*len(me.loop_triangles),'i')
    me.loop_triangles.foreach_get('vertices',a)
    F=a.reshape(-1,3)
    # Bütün gövdeyi taban ve parmaklar dahil tara.
    say=0
    for f in kareler:
        s.frame_set(f)
        me,P=al()
        bv=BVHTree.FromPolygons(P,F,all_triangles=True)
        i,j=np.asarray(bv.overlap(bv),dtype='i').reshape(-1,2).T
        a,c=F[i[i<j]],F[j[i<j]]
        dis=~(a[:,:,None]==c[:,None,:]).any(axis=(1,2))
        adet=np.count_nonzero(dis)
        if adet:
            merkez=R[a[dis]].mean(1);merkez[:,0]=abs(merkez[:,0])
            print('kare',f,'kesisim',adet,'bolge',np.unique((merkez/50).round().astype(int)*50,axis=0).tolist()[:15],flush=True)
        say+=adet
        if f==83:print('Dongu farki mm',np.max(np.abs(P-R)))
    print('Duzey',seviye,'Kare',len(kareler),'toplam',say,flush=True)
if __name__=='__main__':
    import os
    for m in b.modifiers:m.show_viewport=True
    assert [m.type for m in b.modifiers]==['SUBSURF','DISPLACE','ARMATURE']
    print('Duzeltmeler',[k.name for k in b.data.shape_keys.key_blocks])
    tara(1,range(84))
    tara(2,[0,19,25,30,35,45,55,60,65,72,83])