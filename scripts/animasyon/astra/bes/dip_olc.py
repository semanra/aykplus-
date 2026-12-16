"""Dizin dıştan içe eni. Hareket düzlemine dik yön, sol ve sağ ortalama."""
import bpy,sys,numpy as np
from pathlib import Path
D=Path.cwd()
sys.path.insert(0,str(D/'scripts/animasyon'))
from ortak import eklem
def birim(v):return v/np.linalg.norm(v)
def olc():
    sc=bpy.context.scene
    b=bpy.data.objects['AYK_Govde']
    rig=b.parent
    b.modifiers[0].levels=1
    for m in b.modifiers:m.show_viewport=True
    def al(f):
        sc.frame_set(f)
        me=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        pts=np.empty(len(me.vertices)*3,'f')
        me.vertices.foreach_get('co',pts)
        return pts.reshape(-1,3)*1000,me
    base,me=al(0)
    E=np.empty(2*len(me.edges),'i')
    me.edges.foreach_get('vertices',E)
    i,j=E.reshape(-1,2).T
    for f in (39,46):
        P,me=al(f)
        son=[]
        for side,sg in [('L',1),('R',-1)]:
            H,K,A=[np.array(eklem(rig,n+'.'+side))*1000 for n in ['upperleg01','lowerleg01','foot']]
            thigh=birim(K-H)
            tibia=birim(A-K)
            axis=birim(np.cross(thigh,tibia))
            def cap(c,dir,lo,hi):
                d=(P-c)@dir
                ok=(base[:,0]*sg>0)&(base[:,2]>lo)&(base[:,2]<hi)
                a=ok[i]&ok[j]&((d[i]<0)!=(d[j]<0))
                u,v=i[a],j[a]
                section=P[u]+(P[v]-P[u])*(d[u]/(d[u]-d[v]))[:,None]
                return np.ptp((section-c)@axis)
            son.append([cap((H+K)/2,thigh,635,926),cap(K,birim(thigh+tibia),402,720),cap(K*.64+A*.36,tibia,251,515)])
        print('Kare',f,'uyluk/diz/baldır mm',np.mean(son,0),'sol sağ en farkı',np.abs(np.diff(son,axis=0)).max(),flush=True)
for tur in ('final','bes'):
    print('Sahne',tur)
    bpy.ops.wm.open_mainfile(filepath=str(D/'build/animasyon'/tur/'squat.blend'))
    olc()
