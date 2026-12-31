"""elolc.py poz.npz... : her elde avuç topuğu, parmak kökleri ve uçlarının yerden yüksekliği (mm, avuç yanındaki en alçak deri), bilek ve dirsek açıları"""
import numpy as np,sys; from iskel import hd,B; G=np.load("govde2.npz",allow_pickle=True); tl=G["tail"].astype(float)
no=lambda a:np.linalg.norm(a,axis=-1); D=np.load("D_0_B.npz")["P"].astype(float); J=lambda a:hd[B.index(a)].astype(float); aci=lambda a,b:np.degrees(np.arccos(np.clip(a@b/no(a)/no(b),-1,1)))
W=np.load("agirlik.npz"); w=W["W"]; ad=[str(a) for a in W["ad"]]; kol={s:w[:,ad.index("el"+s)]+w[:,ad.index("kl"+s)]>.4 for s in "LR"}
def rij(p,q): cx,cy=p.mean(0),q.mean(0); U,_,V=np.linalg.svd((p-cx).T@(q-cy)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@V))])@V).T; return R,cy-R@cx
def nokta(P,c,s,k=600): d=no(D-c); d[~kol[s]]=9; i=np.argpartition(d,k)[:k]; R,t=rij(D[i],P[i]); return R@c+t
def nok(P,s): return {a:nokta(P,J(b+"."+s),s,n) for a,b,n in[("S","upperarm01",20000),("E","lowerarm01",12000),("H","wrist",6000)]+[(k,f"finger{k}-1",2500) for k in range(1,6)]}
if __name__=="__main__":
  for f in sys.argv[1:]:
    P=np.load(f)["P"].astype(float); print(f)
    for s in "LR":
        n=nok(P,s); bol=lambda c,r:round(1000*(P[kol[s]&(no(D-c)<r)][:,2].min()-.018)); H=J("wrist."+s); O=np.mean([J(f"finger{k}-1.{s}") for k in range(2,6)],0); O2=np.mean([n[k] for k in range(2,6)],0)
        nn=np.cross(n[2]-n["H"],n[5]-n["H"]); nn/=no(nn); print(" ",{"L":"sol","R":"sağ"}[s],"avuç topuğu mm",bol(H+.3*(O-H),.03),"| parmak kökleri",[bol(J(f"finger{k}-1.{s}"),.02) for k in range(2,6)],"| uçlar",[bol(tl[B.index(f"finger{k}-3.{s}")],.02) for k in range(1,6)],"| bilek geriye",round(aci(n["H"]-n["E"],O2-n["H"])),"| dirsek",round(aci(n["S"]-n["E"],n["H"]-n["E"])),"| avuç-zemin eğimi",round(np.degrees(np.arccos(abs(nn[2])))),"\n      omuz",n["S"].round(3),"dirsek",n["E"].round(3),"bilek",n["H"].round(3),"kökler ort",O2.round(3),"üst/ön kol boyu",no(n["S"]-n["E"]).round(3),no(n["H"]-n["E"]).round(3),"omuz-bilek",no(n["S"]-n["H"]).round(3))
