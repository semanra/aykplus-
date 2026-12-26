# bükülmede yumuşak doku düzeltmesi: uyluk altı/popo dolgunluğu, diz kapağı.  python duzelt.py eX.npz çıktı.npz
import numpy as np,sys
import acilim as A
e=dict(np.load(sys.argv[1],allow_pickle=True)); p=np.load("tb_p.npz"); V0=p["V"]; F=p["F"]; a,z=A.ac(V0); g=(p["kolA"]<.3)
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1)); fark=lambda q:abs((a-q+180)%360-180)
w=np.interp(z,[.74,.80,.85,.90,.94,.985,1.03,1.08],[0,.004,.012,.019,.021,.017,.008,0])*(1-sm(25,88,fark(178)))*g
diz=np.zeros(len(V0)); G=lambda q,s,zc,sz:np.exp(-(fark(q)/s)**2-((z-zc)/sz)**2)*g
diz+=.011*G(0,20,.605,.026)-.006*G(0,26,.668,.022)-.007*(G(48,17,.600,.03)+G(312,17,.600,.03))-.005*G(0,18,.562,.013)+.006*G(0,16,.530,.016)
FT=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); Y=e["V"]; P=e["P"]
kom=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); der=np.bincount(kom.ravel(),minlength=len(V0))
def duz(v):
    s=np.zeros_like(v); np.add.at(s,kom[:,0],v[kom[:,1]]); np.add.at(s,kom[:,1],v[kom[:,0]]); return s/der[:,None]
for i,k in enumerate(P):
    v=Y[i]; n=np.zeros_like(v); fn=np.cross(v[FT[:,1]]-v[FT[:,0]],v[FT[:,2]]-v[FT[:,0]]); [np.add.at(n,FT[:,j],fn) for j in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    if ((v-v.mean(0))*n).sum()<0: n=-n
    kk=sm(.15,1.,k); D=w[:,None]*kk*np.array([0,.22,-1.]); D+=(diz*(.35+.65*sm(.1,.8,k)))[:,None]*n
    ay=np.interp(z,[.72,.80,.86,.90,.925,.945,.97,1.0,1.04],[0,.006,.017,.026,.018,.004,-.008,-.007,0])*(1-sm(30,85,fark(172)))*g*(1-kk); D[:,1]+=ay
    D=duz(D); v=v+D
    # kalça kıvrımında kırışığı yumuşat (yalnız arka-alt geçiş)
    kr=(np.exp(-((z-.905)/.05)**2)*(1-sm(40,95,fark(175)))*g*max(kk,.75))[:,None]
    for _ in range(7): v=v+(duz(v)-v)*.5*kr
    k2=(np.exp(-((z-.99)/.055)**2)*(1-sm(35,75,fark(48)))*g*sm(.05,.5,k))[:,None]
    for _ in range(7): v=v+(duz(v)-v)*.55*k2
    # dipte popo altı: köşe yerine yuvarlak geçiş (hacmi geri vererek yumuşat)
    k3=(np.exp(-((z-.950)/.068)**2)*(1-sm(60,115,fark(178)))*g*sm(.35,1.,k))[:,None]
    for _ in range(45):
        for l_ in(.6,-.56): v=v+l_*(duz(v)-v)*k3
    Y[i]=v
e["V"]=Y; np.savez(sys.argv[2],**e)
if __name__=="__main__":
    q=Y[-1]; print([(zt,q[g&(V0[:,0]>0)&(abs(z-zt)<.012)&(fark(182)<33)][:,2].min().round(3)) for zt in(.66,.75,.8,.85,.9,.94,.98,1.02)])
