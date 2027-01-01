"""kol_olc.py poz... : kol boyunca 2 cm'lik dilimler: dilim arası uzama (dinlenmeye göre %), kalınlık oranı, dönüş"""
import numpy as np,sys; from scipy.spatial.transform import Rotation as Ro; from elolc import D,J,rij,w,ad
no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:a/no(a)[...,None]
def dilim(P,s,ts=np.arange(-.02,.50,.02),h=.008):
    S,E,H=J("upperarm01."+s),J("lowerarm01."+s),J("wrist."+s); a,b=no(E-S),no(H-E); kol=w[:,ad.index("kl"+s)]+w[:,ad.index("el"+s)]>.5; i=np.flatnonzero(kol); d=D[i]; k=1 if s=="L" else -1; r=[]
    for t in ts:
        c,u=(S+un(E-S)*t,un(E-S)) if t<a else (E+un(H-E)*(t-a),un(H-E)); q=d-c; m=(abs(q@u)<h)&(no(q-np.outer(q@u,u))<.11); 
        if t<a-.0 and False: pass
        j=i[m]
        if len(j)<200: r.append((t,None,None,None,0)); continue
        R,T=rij(D[j],P[j]); Dc=D[j]-D[j].mean(0); Pc=P[j]-P[j].mean(0); uu=R@u; ax=lambda V,u:np.sqrt(((V-np.outer(V@u,u))**2).sum(1).mean()); r.append((t,R@c+T,R,ax(Pc,uu)/ax(Dc,u),len(j)))
    return r
if __name__=="__main__":
  for f in sys.argv[1:]:
    P=np.load(f)["P"].astype(float)
    for s in "LR":
        r=dilim(P,s); print(f,s); o=[]
        for p,q in zip(r[:-1],r[1:]):
            if p[1] is None or q[1] is None: continue
            o.append(f"{q[0]:.2f}: uzama {100*(no(q[1]-p[1])/.02-1):+.0f} kalınlık {q[3]:.2f} dönüş {np.degrees(Ro.from_matrix(q[2]@p[2].T).magnitude()):.0f}")
        print("  "+"\n  ".join(o))
