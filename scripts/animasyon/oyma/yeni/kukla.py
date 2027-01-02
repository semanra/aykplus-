"""kukla.py : hafif gövde. İskelet duruşu -> bütün köşeler (kemik ağırlığıyla bükme), anında. Et farkı (çözülmüş poz - kukla) yerel eksende saklanır, aradaki karelerde karıştırılır.
Yalnız numpy ister (Blender içinde de çalışır); kemik matrisleri önceden poz_veri() ile hazırlanır. kukla_w.npz ağırlıkları bir kez kurar: python kukla.py"""
import numpy as np,os
KEM=["uylukL","uylukR","kavalL","kavalR","ayakL","ayakR","kusL","kusR","ustL","ustR","onL","onR","elL","elR"]; UST={a+s:b+s for s in "LR" for a,b in(("kaval","uyluk"),("ayak","kaval"),("ust","kus"),("on","ust"),("el","on"))}      # 14: gövde (omurga)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); un=lambda a:np.asarray(a,float)/np.linalg.norm(a)
def quat(R):   # (n,3,3) -> (n,4)
    R=np.asarray(R); K=np.stack([1+R[...,0,0]+R[...,1,1]+R[...,2,2],1+R[...,0,0]-R[...,1,1]-R[...,2,2],1-R[...,0,0]+R[...,1,1]-R[...,2,2],1-R[...,0,0]-R[...,1,1]+R[...,2,2]],-1); a=np.sqrt(np.maximum(K,0))/2; s=np.sign; k=K.argmax(-1); w,x,y,z=np.moveaxis(a,-1,0)
    A=np.stack([R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]],-1); B=np.stack([R[...,1,0]+R[...,0,1],R[...,0,2]+R[...,2,0],R[...,2,1]+R[...,1,2]],-1)
    q0=np.stack([w,*(A[...,i]/np.maximum(4*w,1e-9) for i in range(3))],-1); q1=np.stack([A[...,0]/np.maximum(4*x,1e-9),x,B[...,0]/np.maximum(4*x,1e-9),B[...,1]/np.maximum(4*x,1e-9)],-1); q2=np.stack([A[...,1]/np.maximum(4*y,1e-9),B[...,0]/np.maximum(4*y,1e-9),y,B[...,2]/np.maximum(4*y,1e-9)],-1); q3=np.stack([A[...,2]/np.maximum(4*z,1e-9),B[...,1]/np.maximum(4*z,1e-9),B[...,2]/np.maximum(4*z,1e-9),z],-1)
    return np.take_along_axis(np.stack([q0,q1,q2,q3],-2),k[...,None,None],-2)[...,0,:]
def qdon(q,v): u=q[:,1:]; t=2*np.cross(u,v); return v+q[:,:1]*t+np.cross(u,t)      # v'yi döndür
def qters(q,v): return qdon(q*np.array([1,-1,-1,-1],q.dtype),v)
def rodr(f,a,v): c,s=np.cos(a)[:,None],np.sin(a)[:,None]; return v*c+np.cross(f,v)*s+f*((v@f)[:,None]*(1-c))
class Kukla:
    def __init__(s,idx=None,yol="."):
        z=np.load(f"{yol}/kukla_w.npz"); g=lambda a:z[a] if idx is None else z[a][idx]; s.P=g("P").astype("f4"); s.W=g("W").astype("f4"); s.G=g("G").astype("f4"); s.par=g("par").astype("f4"); s.bu=g("bu").astype("f4"); s.nok=[np.flatnonzero(s.W[:,k]>.002) for k in range(len(KEM))]; s.gi=np.flatnonzero(s.G>.002); s.n=len(s.P); s.sab={k:z[k] for k in("SS","ELL","ELR","fL","fR","bogL","bogR")}; s.el={}
    def el_ver(s,i,X): s.P0=s.P.copy() if not hasattr(s,"P0") else s.P0; s.P0[i]=X      # kapalı el: dinlenme yerinde yeni köşeler
    def bas(s,v):
        """v: poz_veri sözlüğü -> yer (n,3), dönüş (n,4)"""
        V=(s.P0 if hasattr(s,"P0") else s.P).copy(); B=s.sab
        for a,k in(("L",1),("R",-1)):
            fi=float(v["parmak"+a]); i=np.flatnonzero((s.par>0)&(s.P[:,0]*k>0)) if abs(fi)>1e-4 else []
            if len(i): c=B["bog"+a]; V[i]=c+rodr(np.array([1.,0,0],"f4"),-fi*s.par[i],V[i]-c)      # parmaklar yukarı (fi>0): topuk kalkınca yerde düz kalır
            p=float(v["burul"+a]); i=np.flatnonzero((s.bu>0)&(s.P[:,0]*k>0)); c=B["EL"+a].astype("f4"); V[i]=c+rodr(B["f"+a].astype("f4"),p*s.bu[i],V[i]-c)
        O=np.zeros_like(V); Q=np.zeros((s.n,4),"f4"); q0=quat(v["pel"][None]).astype("f4")[0]
        QK={}      # dördey işareti zincir boyunca üst kemiğe göre seçilir: kol 180 dereceye yaklaşınca işaret atlamasın
        def qk(k):
            if k not in QK: q=quat(v["R"][k][None])[0].astype("f4"); u=UST.get(KEM[k]); u0=q0 if u is None else qk(KEM.index(u)); QK[k]=q*(1 if q@u0>=0 else -1)
            return QK[k]
        for k,i in enumerate(s.nok): R,t=v["R"][k].astype("f4"),v["t"][k].astype("f4"); w=s.W[i,k][:,None]; O[i]+=w*(V[i]@R.T+t); Q[i]+=w*qk(k)
        i=s.gi; SS=B["SS"]; f=np.clip((s.P[i,2]-SS[0])/(SS[1]-SS[0]),0,len(SS)-1.001); j=f.astype(int); t=(f-j).astype("f4")[:,None]; ad=min(8,len(SS)); Rm,C=v["Rm"].astype("f4"),v["C"].astype("f4"); p=V[i]; c0=np.stack([0*t[:,0],.030+0*t[:,0],p[:,2]],1); c0[:,2]=s.P[i,2]; RR=Rm[j]*(1-t[:,:,None])+Rm[j+1]*t[:,:,None]; q=np.einsum("nij,nj->ni",RR,p-c0)+C[j]*(1-t)+C[j+1]*t; pel,PC,pt=v["pel"].astype("f4"),v["PC"].astype("f4"),v["pt"].astype("f4"); w=s.G[i][:,None]; O[i]+=w*((q-PC)@pel.T+pt); g=quat(np.einsum("ij,njk->nik",pel,RR)).astype("f4"); g*=np.where(g@q0>=0,1,-1)[:,None]; Q[i]+=w*g
        return O,Q/np.maximum(np.linalg.norm(Q,axis=1,keepdims=True),1e-9)
    def fark(s,v,Y): O,Q=s.bas(v); return qters(Q,(np.asarray(Y,"f4")-O))
    def karis(s,v,D): O,Q=s.bas(v); return O+qdon(Q,D)
def poz_veri(d):
    """duruş sözlüğü -> düz diziler (dış Python'da; scipy ister)"""
    import kemikler as KM; T=KM.kur(d); Rm,C=T["_d"]["_om"]; o=dict(R=np.stack([T[a][0] for a in KEM]),t=np.stack([T[a][1] for a in KEM]),Rm=Rm,C=C,pel=np.asarray(d["pel"],float),pt=np.asarray(d["pt"],float),PC=KM.PC)
    for s in "LR": f=un(KM.WR[s]-KM.EL[s]); o["burul"+s]=float(KM.lg(T["on"+s][0].T@T["el"+s][0])@f); o["parmak"+s]=float(d.get("parmak"+s,0.))
    return o
BOG={"L":np.array([.145,-.128,.010])}; BOG["R"]=BOG["L"]*[-1,1,1]      # ayak parmak kökü çizgisi (dönme ekseni)
def parmak_pay(P): return sm(-.112,-.140,P[:,1]+.35*np.maximum(abs(P[:,0])-.150,0)*-1)*(P[:,2]<.09)*(abs(P[:,0])>.03)
if __name__=="__main__":
    import kemikler as KM; from kemikler import SH,EL,WR,SC,LA,LO,no
    P=np.load("A_ayakta.npz")["P"].astype(float); W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"].astype(float); w/=w.sum(1,keepdims=True); w={a:w[:,i] for i,a in enumerate(ad)}; o=np.zeros((len(P),len(KEM))); G=w["govde"]+w["kalca"]; bu=np.zeros(len(P)); I=KEM.index
    for s,k in(("L",1),("R",-1)):
        o[:,I("uyluk"+s)]=w["uy"+s]; o[:,I("kaval"+s)]=w["bl"+s]; r=sm(.062,.046,P[:,2])*(P[:,0]*k>0); a=w["ay"+s]; o[:,I("ayak"+s)]=a
        K=w["kl"+s]+w["el"+s]; u,f=un(EL[s]-SH[s]),un(WR[s]-EL[s]); b=un(u+f); de=(P-EL[s])@b; on=sm(-.040,.040,de); ku=sm(.045,-.035,(P-SH[s])@u)*.6; el=sm(-.022,.004,(P-WR[s])@f)*(K>.5)
        o[:,I("el"+s)]=K*el; o[:,I("on"+s)]=K*(1-el)*on; o[:,I("ust"+s)]=K*(1-el)*(1-on)*(1-ku); o[:,I("kus"+s)]=K*(1-el)*(1-on)*ku; bu+=(K>.02)*(1-el)*on*sm(.3,1.,((P-EL[s])@f)/LO)
        for c in range(len(KEM)): o[:,c]*=(1-r) if c!=I("ayak"+s) else 1
        G=G*(1-r); o[:,I("ayak"+s)]=o[:,I("ayak"+s)]*(1-r)+r
    t=o.sum(1)+G; o/=t[:,None]; G=G/t; np.savez("kukla_w.npz",P=P.astype("f4"),W=o.astype("f2"),G=G.astype("f2"),par=parmak_pay(P).astype("f2"),bu=bu.astype("f2"),SS=KM.SS,ELL=EL["L"],ELR=EL["R"],fL=un(WR["L"]-EL["L"]),fR=un(WR["R"]-EL["R"]),bogL=BOG["L"],bogR=BOG["R"]); print("kukla_w.npz",os.path.getsize("kukla_w.npz")//10**6,"MB")
