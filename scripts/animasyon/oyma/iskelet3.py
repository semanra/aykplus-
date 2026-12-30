"""python iskelet3.py : 90/90'ın başlangıç ve orta pozunun iskeleti BİRLİKTE çözülür. Topuklar iki pozda aynı noktada (bacak topuk üstünde döner), leğen döner, göğüs az döner; uzuvlar aynı kemik. -> q_bas.npz, q_orta.npz (et2.py için 20 adım)"""
import sys,numpy as np
sys.argv=["x","govde3.npz","x"]; s_=open("poz6.py",encoding="utf8").read(); exec(s_[:s_.index("KP=dict(")])
Z=np.load("p12.npz"); xs=Z["x"]; Ms=Z["M"][-1]; ZE=.018; OK_=float(__import__('os').environ.get('OTURMA','.016')); D2=np.radians; eul=lambda R:Ro.from_matrix(R).as_euler("ZXY",degrees=True)
Ez=lambda z_,x_=0,y_=0:Ro.from_euler("ZXY",[z_,x_,y_]).as_matrix()
hp=np.array([.150,.058,.030]); KUR=[np.array([.05,.05,.988]),np.array([.05,.045,1.033])]   # topuk noktası, oturma kemiği
dz=lambda s:h0[bi["lowerleg01."+s]]; ka=lambda s:h0[bi["upperleg01."+s]]; bl=lambda s:h0[bi["foot."+s]]; YN=dict(L=yar,R=ayn)
wv=lambda T,b,v:T[b][:3,:3]@v
def poz(x):  # 0:3 kök yaw,eğim,yan  3:6 kök yer  6:9 omurga (yaw,eğim,yan)  9:17 sol  17:25 sağ
    R={"root":Ez(*x[:3])}; q=Ro.from_matrix(Ez(*x[6:9])).as_rotvec()/5; [R.__setitem__(b,rv(q)) for b in SP]
    for s,o in(("L",9),("R",17)): R["upperleg01."+s]=rv(x[o:o+3]); R["lowerleg01."+s]=rv([x[o+3],0,x[o+4]]); R["foot."+s]=rv(x[o+5:o+8])
    return R,x[3:6]
sim=lambda m:np.r_[0,m[0],0,0,m[1],m[2],0,m[3],0,m[4:7],m[7],m[8],m[9:12],m[4]*1,-m[5],-m[6],m[7],-m[8],m[9],-m[10],-m[11]]
AY={"L":xs[14:17],"R":xs[22:25]}
AV=V[(V[:,0]>.05)&(V[:,2]<.13)]; TPK=AV[(AV[:,1]>.02)]; ON_=AV[(AV[:,1]<-.11)&(AV[:,2]<.06)]; ORT=AV[(AV[:,1]<.02)&(AV[:,1]>-.11)]
enal=lambda T,s,A_:(ap4(T["foot."+s],A_*YN[s])[:,2]).min()
ap4=lambda m,A_:A_@m[:3,:3].T+m[:3,3]
def ris(p):
    w,d=p[:2]; r=[(w-.35)/.015,(d-.55)/.012]; X=p[2:27]; m=p[27:39]
    T=fk(*poz(X)); r+=[(X[0]-D2(32))/D2(3),(X[1]+D2(8))/D2(5),X[2]/D2(5),(X[3]+.018)/.008,(X[4]-0)/.05]
    g=eul(T["spine01"][:3,:3]); r+=[(g[0]-3)/2,(g[1]+3)/2,g[2]/2.5]
    for s,k in(("L",1),("R",-1)):
        o=9 if s=="L" else 17; h=ap(T,"foot."+s,hp*YN[s]); r+=[(h[0]-k*w)/.004,(h[1]+d)/.004,(ap(T,"lowerleg01."+s,dz(s))[2]-ZE-.047)/.004,(ap(T,"foot."+s,bl(s))[2]-ZE-(.050 if s=="L" else .070))/.02]
        r+=[(min(ap(T,"root",q*YN[s])[2] for q in KUR)-ZE-(OK_ if s=="L" else OK_+.004))/.005]; r+=[(X[o+3]-D2(100))/D2(14),X[o+4]/D2(8)]; r+=list((X[o+5:o+8]-AY[s])/D2(np.array([14,12,12]) if s=='L' else np.array([5,5,5])))
        r+=[(enal(T,s,TPK)-ZE-.001)/.002,(enal(T,s,ON_)-ZE-.002)/.003,min(enal(T,s,ORT)-ZE,0)/.002] if s=='L' else [(enal(T,s,TPK)-ZE-.001)/.002,(enal(T,s,ON_)-ZE-.002)/.003,min(enal(T,s,ORT)-ZE,0)/.002]
    T=fk(*poz(sim(m))); g=eul(T["spine01"][:3,:3]); r+=[(m[0]+D2(24))/D2(4),(g[1]+4)/2,(m[1]+.045)/.008]
    h=ap(T,"foot.L",hp); r+=[(h[0]-w)/.004,(h[1]+d)/.004]; F=eul(T["foot.L"][:3,:3]@np.eye(3)); r+=[(F[0]-14)/3,F[1]/1.,F[2]/1.,(enal(T,'L',ON_)-ZE-.001)/.002,(enal(T,'L',TPK)-ZE-.001)/.002]
    r+=[(min(ap(T,"root",q)[2] for q in KUR)-ZE-OK_+.017)/.004,m[8]/D2(8)]; kn=ap(T,"lowerleg01.L",dz("L")); r+=[(kn[0]-(h[0]*.80))/.03]
    return np.array(r,float)
def yerel(kok,d,s): # dünya yönlerinden kalça dönüşü (kök çerçevesinde)
    d=np.array(d,float); d/=np.linalg.norm(d); s=np.array(s,float); y=s-(s@d)*d; y/=np.linalg.norm(y); return Ro.from_matrix(Ez(*kok).T@np.stack([np.cross(y,-d),y,-d],1)).as_rotvec()
en=None
for d0 in(.50,.60):
    k=[D2(32),D2(-8),0]; X0=np.r_[k,0,0,.17,D2(-26),D2(5),0,yerel(k,[.4,-.12,-.05],[-.15,-.5,0]),1.6,0,AY["L"],yerel(k,[.25,-.32,-.05],[-.55,-.2,0]),1.6,0,AY["R"]]
    k=[0,D2(-24),0]; m0=np.r_[k[1],0,.17,D2(17),yerel(k,[.5,-.65,.85],[.1,-.55,-.7]),1.9,0,.6,0,0]
    q=least_squares(ris,np.r_[.36,d0,X0,m0],x_scale=np.r_[.05,.1,np.full(37,.2)],max_nfev=300)
    print(d0,q.cost.round(1)); en=q if en is None or q.cost<en.cost else en
p=en.x; w,d=p[:2]; print("topuklar ±%.3f, y -%.3f"%(w,d))
def yaz(ad,X):
    T=fk(*poz(X)); print(ad,"kök yaw/eğim/yan",np.degrees(X[:3]).round(0),"göğüs",eul(T["spine01"][:3,:3]).round(0),"kök yer",X[3:6].round(3))
    for s in "LR": o=9 if s=="L" else 17; print("  ",s,"diz",ap(T,"lowerleg01."+s,dz(s)).round(3),"bilek",ap(T,"foot."+s,bl(s)).round(3),"topuk",ap(T,"foot."+s,hp*YN[s]).round(3),"parmak",ap(T,"foot."+s,uc*YN[s]).round(3),"diz bük %.0f"%np.degrees(X[o+3]),"oturma kemiği %.3f"%min(ap(T,"root",q*YN[s])[2] for q in KUR),"ayak",np.degrees(X[o+5:o+8]).round(0))
    kol=[b for b in B if any(q in b for q in("clav","shoulder","arm","wrist","finger","metac"))]; N=20; M=[]
    for t in np.linspace(0,1,N):
        R,k=poz(X*t); T=fk(R,h0[0]*(1-t)+k*t)
        for b in sira:
            if b in kol: e=E[b]; m_=rv(Ro.from_matrix(Ms[bi[e],:3,:3].T@Ms[bi[b],:3,:3]).as_rotvec()*t); m=np.eye(4); m[:3,:3]=T[e][:3,:3]@m_; m[:3,3]=T[e][:3,:3]@h0[bi[b]]+T[e][:3,3]-m[:3,:3]@h0[bi[b]]; T[b]=m
        M.append(np.stack([T[b] for b in B]))
    np.savez(ad,M=np.array(M),P=np.linspace(0,1,N),kam=xs[5:9],w=w,d=d)
yaz("q_bas.npz",p[2:27]); yaz("q_orta.npz",sim(p[27:39]))
