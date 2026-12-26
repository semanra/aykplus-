# boyun yüzeylerine dokuda kendi yerini ver (asıl açılımda iki yarı üst üste): silindirik, u .795-.995, v .50-.72
def boyun_uv(me,V):
    import numpy as np
    nL=len(me.loops); li=np.empty(nL,int); me.loops.foreach_get('vertex_index',li); uv=np.empty(nL*2); L=me.uv_layers['Lif'].data; L.foreach_get('uv',uv); uv=uv.reshape(-1,2); n=0
    for p in me.polygons:
        r=np.arange(p.loop_start,p.loop_start+p.loop_total)
        if uv[r,0].min()<.785 or V[li[r],2].mean()<1.45: continue
        P=V[li[r]]; a=np.arctan2(P[:,0],-(P[:,1]+.012))/(2*np.pi)      # 0 ön, seam arkada
        if a.max()-a.min()>.5: a=np.where(a<0,a+1,a) if P[:,0].mean()>=0 else np.where(a>0,a-1,a)
        uv[r,0]=.895+a*.19; uv[r,1]=.50+(P[:,2]-1.48)*.95; n+=1
    L.foreach_set('uv',uv.ravel()); me.update(); print("BOYUNUV",n,uv.min(0),uv.max(0))
