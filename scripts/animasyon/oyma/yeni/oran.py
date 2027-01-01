"""oran.py : yeni vücut oranı. E_ayakta (eski ayakta) -> A_ayakta (yeni ayakta = bütün duruşların dinlenme hâli), baş BA_ayakta, kemik merkezleri kemik.npz.
Kaval ekseni boyunca kısalır, üst kol ve ön kol uzar, ayak ve el küçülür. Köşe numarası ve etiket değişmez. Ortam: KIS (kaval kısalması m), UKOL, OKOL (uzama m), AYAK, EL (ölçek), BALD (baldır kalınlığı çarpanı)"""
import numpy as np,os
F=lambda a,b:float(os.environ.get(a,b)); no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:a/no(a)[...,None]; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
K=np.load("E_ayakta.npz"); P=K["P"].astype(float); G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; hd=G["head"].astype(float).copy(); tl=G["tail"].astype(float).copy(); Q=np.load("B_din.npz")["Q"]; D=np.load("D_0_B.npz")["P"].astype(float)
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"].astype(float); w/=w.sum(1,keepdims=True); A={a:w[:,i] for i,a in enumerate(ad)}; J=lambda a:G["head"][B.index(a)].astype(float)
def integ(t,bol,oran0):   # bol: (başlangıç,bitiş,rampa): orada eğim değişir; toplam kayma = oran0
    s=np.linspace(-.3,.9,2401); a,b,r=bol; f=sm(a,a+r,s)*sm(b,b-r,s); c=np.cumsum(f)*(s[1]-s[0]); return np.interp(t,s,c/c[-1]*oran0),(f.max()*oran0/c[-1])
KIS,UK,OK,AY,EL,BAL=F("KIS",.112),F("UKOL",.058),F("OKOL",.014),F("AYAK",.89),F("EL",.945),F("BALD",.95)
def bacak(X,s,wb):   # X noktaları; wb: bacağa ait mi
    k=1 if s=="L" else -1; kc,an=J("lowerleg01."+s),J("foot."+s); ax=un(an-kc); t=(X-kc)@ax; u,eg=integ(t,(.040,.525,.11),KIS); Y=X-ax*u[:,None]
    c=kc+ax*np.clip(t,0,.6)[:,None]; q=1-(1-BAL)*sm(.05,.16,t)*sm(.60,.42,t); Y=Y+((X-c)-((X-c)@ax)[:,None]*ax)*(q-1)[:,None]   # baldır kalınlığı
    a2=an-ax*KIS; f=sm(.150,.075,X[:,2]); m=np.array([AY,AY,.95]); Y=Y+f[:,None]*((Y-a2)*(m-1)); return np.where(wb[:,None],Y,X),eg
def kol(X,s,wk,we):
    sh,el,wr=J("upperarm01."+s),J("lowerarm01."+s),J("wrist."+s); a1=un(el-sh); a2=un(wr-el); t1=(X-sh)@a1; u1,e1=integ(t1,(-.01,.225,.07),UK); t2=(X-el)@a2; u2,e2=integ(t2,(.03,.22,.06),OK); h=sm(-.03,.03,t2)   # h: ön kol payı
    Y=X+(a1*(u1*(1-h)+UK*h)[:,None]+a2*(u2*h)[:,None])*wk[:,None]; w2=wr+a1*UK+a2*OK; f=we*sm(-.015,.02,(X-wr)@a2); return Y+f[:,None]*(Y-w2)*(EL-1),(e1,e2)
x,z=P[:,0],P[:,2]; kt={s:A["kl"+s]+A["el"+s] for s in "LR"}; O=P.copy(); bk=(z<.75)&(kt["L"]+kt["R"]<.5)
for s,k in(("L",1),("R",-1)):
    O2,eg=bacak(P,s,bk&(x*k>0)); m=bk&(x*k>0); O[m]=O2[m]; 
    wk=sm(.0,.85,kt[s]); O2,e=kol(P,s,wk,A["el"+s]/np.maximum(kt[s],1e-9)); m=kt[s]>1e-4; O[m]=O2[m]
print("kavalda en çok kısalma oranı",round(1-eg,3),"üst kol/ön kol uzama",np.round(np.array(e)+1,3))
# kemikler
H2=hd.copy()
for i,b in enumerate(B):
    s=b[-1]; 
    if s not in "LR": continue
    q=hd[i][None]
    if b.startswith(("lowerleg02","foot","toe")): H2[i]=bacak(q,s,np.array([True]))[0][0]
    if b.startswith(("upperarm02","lowerarm","wrist","finger","metac")): H2[i]=kol(q,s,np.ones(1),np.ones(1) if b.startswith(("finger","metac")) else np.zeros(1))[0][0]
zk=O[:,2].min()-.0; dz=-zk+.0; yok=np.array([0,0,1.])
O[:,2]+=dz; H2[:,2]+=dz; h=dict(np.load("BE_ayakta.npz")); h["V"]=h["V"].astype(float); h["V"][:,2]+=dz
mi=np.load("ayna.npy"); print("ayna farkı mm",(1000*no(O[mi]*[-1,1,1]-O)).max().round(2))
a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),len(O)) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum())
np.savez("A_ayakta.npz",P=O.astype("f4"),N=N.astype("f4")); h["V"]=h["V"].astype("f4"); np.savez("BA_ayakta.npz",**h); np.savez("kemik.npz",ad=np.array(B),yer=H2,dz=dz)
j=lambda a:H2[B.index(a)]; H=h["V"][:,2].max(); say=lambda t,v:print(f"{t:22s} {100*v:6.1f} cm  %{100*v/H:5.1f}")
print("BOY",round(100*H,1)); say("bilek yerden",j("foot.L")[2]); say("diz yerden",j("lowerleg01.L")[2]); say("kalça yerden",j("upperleg01.L")[2]); say("omuz yerden",j("upperarm01.L")[2]); say("uyluk",no(j("upperleg01.L")-j("lowerleg01.L"))); say("kaval",no(j("foot.L")-j("lowerleg01.L"))); say("üst kol",no(j("upperarm01.L")-j("lowerarm01.L"))); say("ön kol",no(j("wrist.L")-j("lowerarm01.L"))); say("omuz-bilek",no(j("upperarm01.L")-j("lowerarm01.L"))+no(j("wrist.L")-j("lowerarm01.L")))
m=(O[:,0]>0)&(D[:,2]<.07); say("ayak boyu",np.ptp(O[m][:,1])); say("çene yerden",h["V"][:,2].min())
