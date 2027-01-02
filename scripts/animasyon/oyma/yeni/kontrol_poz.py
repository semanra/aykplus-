"""kontrol_poz.py : poz ölçümleri. olc(H,d,A,O,K): açılar, ayak teması, diz-ayak ucu yönü, denge, zemine ve alete girme"""
import numpy as np; from poz import *
BAS=np.load("BA_ayakta.npz")["V"].astype(float)
def olc(H,d,A,O,K,yaz=True):
    a=aci(d); T=kur(d); r={}; ap=lambda b,p:T[b][0]@p+T[b][1]
    for s in "LR":
        q=a[s]; k=k_[s]; ay=(K.W[:,4 if s=="L" else 5]>.9); z=O[ay,2]; tb=T["ayak"+s][0]@np.array([np.sin(rd(HD))*k,-np.cos(rd(HD)),0]); dz_=q["diz"]-q["kalca"]*.0-q["bilek"]; fy=np.degrees(np.arctan2(tb[0]*k,-tb[1])); ky=np.degrees(np.arctan2((q["diz"]-.5*(q["kalca"]+q["bilek"]))[0]*k,-(q["diz"]-.5*(q["kalca"]+q["bilek"]))[1])); to=ap("ayak"+s,AN[s]+TB["topuk"+s])
        r[s]=dict(diz=180-q["diz_ic"],kalca=q["bukum"],acma=q["acma"],dirsek=180-q["dirsek_ic"],kol_govde=round(float(np.degrees(np.arccos(np.clip(un(q["dirsek"]-q["omuz"])@-T["gogus"][0][:,2],-1,1)))),1),bilek=round(d.get("bilek_"+s,0),1),ayak_z=(round(z.min()*1000,1),round(np.percentile(z,20)*1000,1)),ayak_ucu=round(fy,1),diz_yonu=round(ky,1),topuk=to.round(3).tolist())
    yuk=[(getattr(H,n.upper()+"_KG",{"bar":60,"dL":12,"dR":12,"d":20}.get(n,0)),M[:3,3]) for n,M in A.items()]; c=agirlik_merkezi(d,yuk); r["agirlik_merkezi"]=c.round(3).tolist(); r["en_alcak"]=round(float(O[:,2].min())*1000,1); r["bilgi"]=d.get("_bilgi")
    bas=gov(T["_d"],BAS,1.75+dz); el=(K.W[:,12]+K.W[:,13])>.5; X=np.r_[O,bas]; e2=np.r_[el,np.zeros(len(bas),bool)]
    for n,t,p in H.ALET:
        if n in A and t in("bar","dambil"):
            M=A[n]; q=(X-M[:3,3])@M[:3,:3]; rr=np.hypot(q[:,1],q[:,2]); ax=abs(q[:,0]); g=p.get("tut",.066); rb=np.where(ax<(p.get("px",.60)-.03 if t=="bar" else g),.0140,p.get("pr",.185) if t=="bar" else .052); uc=p.get("px",.6)+.25 if t=="bar" else g+.062; m=ax<uc; dd=rr-rb; j=np.argmin(np.where(m&~e2,dd,9)); r[n+"_govde_mm"]=round(float(dd[j])*1000,1); r[n+"_nerede"]=("bas" if j>=len(O) else "%.2f,%.2f,%.2f"%tuple(X[j])); r[n+"_el_mm"]=round(float(np.percentile(dd[m&e2&(ax<g)] if t!="bar" else dd[m&e2],.5))*1000,1)
    if yaz:
        for s in "LR": print(" ",s," ".join(f"{a}={(list(map(float,b)) if isinstance(b,tuple) else (b if isinstance(b,list) else float(b)))}" for a,b in r[s].items()))
        print("  ağırlık merkezi",r["agirlik_merkezi"],"en alçak mm",r["en_alcak"],{k:v for k,v in r.items() if k[:2] in("ba","dL","dR","d_") and "_" in k},r["bilgi"])
    return r
