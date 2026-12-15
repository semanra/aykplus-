"""Kol fleksiyonu sırasında omuz hacmini koruyan poz düzeltmeleri.
İskeletin doğrusal karışımında kaybolan kesiti, komşu kenarların
uzunluk ve yönlerini koruyarak üç örnek açıda geri kurar."""
import bpy
import numpy as np
from math import atan2
from mathutils import Vector

def donus(M):
    u,_,v=np.linalg.svd(M)
    u[:,:,2]*=np.linalg.det(u@v)[:,None]
    return u@v

def coz(P,Q,J,kenar,maske):
    # Yerel katılık (ARAP). Göğüs, boyun ve pazunun altı sınır koşulu.
    n=len(P)
    ids=np.where(maske)[0]
    a,c=kenar[maske[kenar].any(1)].T
    a,c=np.r_[a,c],np.r_[c,a]
    e=P[a]-P[c]
    w=1/np.maximum(.009,np.linalg.norm(e,axis=1))
    w/=np.median(w)
    L=np.zeros((len(ids),n))
    ix=np.full(n,-1)
    ix[ids]=np.arange(len(ids))
    k=maske[a]
    np.add.at(L,(ix[a[k]],a[k]),w[k])
    np.add.at(L,(ix[a[k]],c[k]),-w[k])
    # Yumuşak bağlar hacmin dönme merkezinden uzaklaşmasını sınırlar.
    pin=.024
    inv=np.linalg.inv(L[:,ids]+pin*np.eye(len(ids)))
    base=pin*Q[ids]-L[:,~maske]@Q[~maske]
    R=donus(J)
    oncu=R.copy()
    V=Q.copy()
    for _ in range(14):
        rhs=np.zeros_like(P)
        d=((R[a]+R[c])@e[:,:,None])[:,:,0]*.5
        np.add.at(rhs,a,d*w[:,None])
        V[ids]=inv@(base+rhs[ids])
        # Her yerel dönüşümün yansımasız en yakın ortogonal matrisi
        C=oncu*.00014
        np.add.at(C,a,(V[a]-V[c])[:,:,None]*e[:,None,:]*w[:,None,None])
        R[ids]=donus(C[ids])
    return V

def kur(b,rig):
    eski={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
    import squat
    me=b.data
    kem={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    def poz():
        bpy.context.view_layer.update()
        ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([v.co[:] for v in ev.data.vertices])
    def matris():
        M={i:np.array((rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()).to_3x3()) for i,n in kem.items()}
        return np.array([sum((M[i]*w for i,w in wg),np.zeros((3,3))) for wg in agirlik])
    squat.temel()
    squat.poz(0)
    ref=poz()
    x,y,z=ref.T
    omuz=(abs(x)>.097)&(z>1.255)&(z<1.610)
    edges=np.array([e.vertices[:] for e in me.edges])
    # Sınırın bir sıra dışını da çözücüye ver.
    sec=np.unique(edges[omuz[edges].any(1)])
    index=np.full(len(ref),-1)
    index[sec]=np.arange(len(sec))
    kenar=index[edges[omuz[edges].any(1)]]
    agirlik=[]
    for i in sec:
        gr=[(a.group,a.weight) for a in me.vertices[int(i)].groups if a.group in kem]
        agirlik.append([(j,w/sum(t for _,t in gr)) for j,w in gr])
    M0=np.linalg.inv(matris())
    keys=[]
    def aci(s):
        q=rig.pose.bones['upperarm01.'+s].matrix_basis.to_quaternion()
        return abs(2*atan2(q.x,q.w))
    acilar=[aci('L')]
    for t in (.32,.5,1):
        squat.poz(t)
        Q=poz()[sec]
        M=matris()
        V=coz(ref[sec],Q,M@M0,kenar,omuz[sec])
        # Kol yataya geldiğinde ön başı, pazu ile akromion arasındaki
        # çukura doğru kaldır. Ölçüm omuz ekleminin yerel çevresinde.
        pivot=np.array(squat.eklem(rig,'upperarm01.L'))
        u=abs(V[:,0])-pivot[0]
        v=V[:,1]-pivot[1]
        h=V[:,2]-pivot[2]
        guc=np.clip((aci('L')-.75)/1.1,0,1)
        tepe=np.exp(-((v+.083)/.075)**2-((u-.004)/.075)**2)
        ust=np.clip((h+.058)/.076,0,1)
        V[:,2]+=.019*guc*tepe*ust**2*(3-2*ust)
        X,Y,Z=ref[sec].T
        kapak=np.exp(-((abs(X)-.20)/.064)**2-((Y+.061)/.145)**2-((Z-1.51)/.091)**2)
        V[:,1]+=guc*kapak*((Y+.055)*.11+(Z-1.5)*.13)
        delta=(np.linalg.inv(M)@(V-Q)[:,:,None])[:,:,0]
        gecis=np.clip((Z-1.265)/.09,0,1)
        delta*=(gecis**2*(3-2*gecis))[:,None]
        keys.append(delta)
        acilar.append(aci('L'))
    for pb in rig.pose.bones:pb.matrix_basis=eski[pb.name]
    b.shape_key_add(name='Temel',from_mix=False)
    for s,taraf in [('L',1),('R',-1)]:
        for j,delta in enumerate(keys,1):
            sk=b.shape_key_add(name='Omuz.%s.%d'%(s,j),from_mix=False)
            for i,du in zip(sec,delta):
                if x[i]*taraf>0 and omuz[i]:sk.data[int(i)].co+=Vector(du)
            drv=sk.driver_add('value').driver
            drv.type='SCRIPTED'
            var=drv.variables.new()
            var.name='a'
            var.type='TRANSFORMS'
            tar=var.targets[0]
            tar.id=rig
            tar.bone_target='upperarm01.'+s
            tar.transform_space='LOCAL_SPACE'
            tar.transform_type='ROT_X'
            tar.rotation_mode='SWING_TWIST_X'
            lo,hi=acilar[j-1:j+1]
            son='1' if j==len(keys) else '(%f-abs(a))/%f'%(acilar[j+1],acilar[j+1]-hi)
            drv.expression='max(0,min((abs(a)-%f)/%f,%s))'%(lo,hi-lo,son)
    bpy.context.view_layer.update()