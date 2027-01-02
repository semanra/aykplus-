"""olc_film.py NO [f|t] : bitmiş filmin her karesini ölçer (et farkı dahil gövde): eklem açıları, basan ayak kayması, üç nokta teması, zemine girme, diz-ayak ucu yönü, alete girme, el-tutamak, sıçrama, denge -> y/h/NO/olcum.json + özet"""
import sys,json,importlib,numpy as np; sys.path[:0]=["h"]; from poz import *; import kukla as KK
no_=sys.argv[1]; kl=sys.argv[2] if len(sys.argv)>2 else "f"; H=importlib.import_module("h"+no_); d_=f"y/h/{no_}"; J=json.load(open(f"{d_}/{kl}/is.json")); idx=np.arange(0,2397665,6); K=KK.Kukla(idx); yer=np.full(2397665,-1); yer[idx]=np.arange(len(idx))
if J["el"]:
    E_=np.load(J["el"]); [K.el_ver(yer[E_["i"+s]][yer[E_["i"+s]]>=0],E_["X"+s][yer[E_["i"+s]]>=0]) for s in "LR"]
V=np.load(f"{d_}/{kl}/veri.npz"); V={a:V[a] for a in V.files}; D=[np.load(p)["D"][idx] for p in J["fark"]]; YA=KK.sm(-.03,.03,K.P[:,0])[:,None]; PF=[]; IK=getattr(H,"IKI",False)
for k in J["kareler"]:
    v={a:V[a][k["i"]] for a in V}; w,wr=k["w"],k.get("wR",k["w"]); L=sum(x*q for x,q in zip(w,D)); R=L if w==wr else sum(x*q for x,q in zip(wr,D)); PF.append(K.karis(v,(L*YA+R*(1-YA)).astype("f4")))
P=np.stack(PF); n=len(P); el=(K.W[:,12]+K.W[:,13])>.5; rap={}; P0=K.P; UU=[k["u"] for k in J["kareler"]]
A=[]
import inspect
for k in J["kareler"]:
    d,al=(H.poz2(*k["uv"]) if IK and k.get("uv") else H.poz(k["u"])); q=aci(d); yuk=[(getattr(H,a.upper()+"_KG",0),np.array(M)[:3,3]) for a,M in k["alet"].items()]; A.append((q,agirlik_merkezi(d,yuk),d))
for s in "LR":
    k=k_[s]; r=rap[s]={}
    for a in("diz_ic","bukum","acma","dirsek_ic"): x=np.array([float(q[0][s][a]) for q in A]); x=180-x if a.endswith("_ic") else x; r[a.replace("_ic","_bukum")]=[round(x[0],1),round(x[n//2],1),round(x[-1],1)]
    fy=[]; 
    for q,_,d in A: T=kur(d); tb=T["ayak"+s][0]@np.array([np.sin(rd(HD))*k,-np.cos(rd(HD)),0]); o=.5*(q[s]["kalca"]+q[s]["bilek"]); v=(q[s]["diz"]-o); fy.append((np.degrees(np.arctan2(tb[0]*k,-tb[1])),np.degrees(np.arctan2(v[0]*k,-v[1])) if no(v[:2])>.05 else np.nan))
    fy=np.array(fy); m=np.isfinite(fy[:,1])
    if m.any(): r["ayak_ucu"]=round(float(fy[0,0]),1); r["diz_ayakucu_farki_en_cok"]=round(float(np.abs(fy[m,1]-fy[m,0]).max()),1)
    # üç temas bölgesi (dinlenme yeri)
    B=dict(topuk=(abs(P0[:,0]*k-.125)<.02)&(P0[:,1]>.025)&(P0[:,1]<.055),bas=(abs(P0[:,0]*k-.118)<.014)&(abs(P0[:,1]+.128)<.012),serce=(abs(P0[:,0]*k-.184)<.012)&(abs(P0[:,1]+.112)<.012))
    for a,m in B.items():
        m=m&(P0[:,2]<.006); z=P[:,m,2].min(1)*1000; bas=z<3.5; r[a+"_z_mm"]=[round(float(z.min()),1),round(float(z.max()),1)]
        if bas.any(): c=P[:,m,:2].mean(1)[bas]; r[a+"_kayma_mm"]=round(1000*float(np.linalg.norm(c-c.mean(0),axis=1).max()*2),1)
rap["zemine_giren_en_cok_mm"]=round(float(P[:,:,2].min()*1000),1)
ic={}; yk={}
for ad,tip,p in H.ALET:
    for j,k in enumerate(J["kareler"]):
        M=np.array(k["alet"][ad]); q=(P[j]-M[:3,3])@M[:3,:3]
        if tip in("bar","dambil"):
            rr=np.hypot(q[:,1],q[:,2]); ax=abs(q[:,0]); g=p.get("tut",.066); px=p.get("px",.6); rb=np.where(ax<(px-.03 if tip=="bar" else g),.0135,p.get("pr",.185) if tip=="bar" else p.get("r",.052)); m=ax<(px+.25 if tip=="bar" else g+p.get("boy",.062)); dd=rr-rb; ic.setdefault(ad,[]).append(1000*dd[m&~el].min()); h=m&el&(ax<(px-.03 if tip=="bar" else g)); yk.setdefault(ad,[]).append((1000*dd[h].min() if h.any() else np.nan,100*float((dd[h]<.004).mean()) if h.any() else 0))
        if tip=="barfiks": rr=np.hypot(q[:,1],q[:,2])-.0145; m=abs(q[:,0])<.7; ic.setdefault(ad,[]).append(1000*rr[m&~el].min()); yk.setdefault(ad,[]).append((1000*rr[m&el].min(),0))
for a,x in ic.items(): rap[a+"_govde_en_yakin_mm"]=round(float(np.min(x)),1)
for a,x in yk.items(): x=np.array(x); rap[a+"_el_en_yakin_mm"]=[round(float(np.nanmin(x[:,0])),1),round(float(np.nanmax(x[:,0])),1)]
for f in getattr(H,"DUZ",[]):
    g=(P-f["c"])@f["n"]; iu=(abs((P-f["c"])@f["u"])<f["lu"]-.01)&(abs((P-f["c"])@f["w"])<f["lw"]-.01)&(g>-.06); rap.setdefault("sehpa_girme_mm",[]).append(round(1000*float(np.where(iu,g,9).min()),1))
if n>4: h=np.linalg.norm(P[2:]-2*P[1:-1]+P[:-2],axis=2)*1000; v=np.linalg.norm(np.diff(P,axis=0),axis=2)*1000; rap["en_hizli_kare_mm"]=round(float(v.max()),1); rap["en_buyuk_sicrama_mm"]=round(float(h.max()),1); j_=np.unravel_index(h.argmax(),h.shape); rap["sicrama_yeri"]=[int(j_[0])+1,round(UU[j_[0]+1],3),K.P[j_[1]].round(3).tolist()]; print("sıçrama/kare",h.max(1).round(0).astype(int).tolist())
c=np.array([x[1] for x in A]); rap["agirlik_merkezi_y"]=[round(float(c[:,1].min()),3),round(float(c[:,1].max()),3)]; rap["agirlik_merkezi_x"]=[round(float(c[:,0].min()),3),round(float(c[:,0].max()),3)]; rap["taban_y"]=[round(float(min(P[0][P[0][:,2]<.01][:,1])),3),round(float(max(P[0][P[0][:,2]<.01][:,1])),3)] if (P[0][:,2]<.01).any() else None
json.dump(rap,open(f"{d_}/olcum.json","w"),ensure_ascii=False,indent=1); print(json.dumps(rap,ensure_ascii=False))
