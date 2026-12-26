# üç görünüşü (ön/yan/arka) figürün UV dokusuna giydirir: tb_renk (gri), tb_mask (r=bölge, g=ana kas). python boya.py gvX.npz T
import sys,numpy as np,cv2
from scipy import ndimage as ndi
from boya_ortak import *
D=np.load(sys.argv[1],allow_pickle=True); T=int(sys.argv[2]); F=D["faces"]; b=[str(x) for x in D["bones"]]; hd=D["head"]; W=D["W"]/D["W"].sum(1,keepdims=True)
V=apoz(D); kolA=W[:,[i for i,n in enumerate(b) if n.startswith(("upperarm","lowerarm","wrist","finger","metac"))]].sum(1)
# bacakları resimdeki gibi içe al
for s,sg in(("L",1),("R",-1)):
    h=hd[b.index("upperleg01."+s)]; a=np.radians(5.6)*sg; w=W[:,[i for i,n in enumerate(b) if n.endswith("."+s) and n.startswith(("upperleg","lowerleg","foot","toe"))]].sum(1)[:,None]
    q=V-h; R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); V=V*(1-w)+w*(q@R.T+h)
V[:,2]-=V[:,2].min(); FT=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
N=np.zeros_like(V); fn=np.cross(V[FT[:,1]]-V[FT[:,0]],V[FT[:,2]]-V[FT[:,0]]); [np.add.at(N,FT[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)
if ((V-V.mean(0))*N).sum()<0: N=-N
KOL_YAN=np.array([(840,440),(905,408),(985,440),(1022,500),(1002,545),(1003,620),(998,700),(1002,790),(988,812),(972,870),(937,925),(893,1010),(884,1060),(880,1190),(858,1245),(780,1275),(730,1250),(695,1125),(755,1050),(800,1008),(838,950),(848,870),(862,800),(902,745),(866,695),(858,600),(836,520)])
def poli(sh,P,ayna=None,yum=1.6):
    m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],255,cv2.LINE_AA)
    if ayna: Q=np.array(P); Q[:,0]=2*ayna-Q[:,0]; cv2.fillPoly(m,[Q.astype(np.int32)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(m.astype('f')/255,(0,0),yum)
B={}
B["on"]=dict(bolge=[[(708,930),(745,962),(790,1028),(830,1090),(858,1130),(872,1145),(874,1230),(862,1310),(848,1385),(842,1450),(830,1500),(803,1520),(780,1514),(765,1482),(757,1432),(735,1432),(732,1457),(720,1467),(700,1452),(650,1300),(640,1200),(655,1080),(680,990)]],
 ana=[[(745,1010),(765,1040),(785,1110),(797,1200),(795,1280),(780,1350),(766,1412),(755,1428),(735,1428),(722,1402),(708,1320),(702,1240),(703,1150),(712,1100),(728,1060)],[(703,1150),(678,1180),(655,1230),(655,1290),(675,1360),(690,1420),(703,1457),(722,1467),(735,1447),(728,1410),(708,1330),(702,1240)],[(797,1250),(812,1300),(828,1370),(831,1440),(823,1497),(803,1518),(785,1514),(768,1492),(760,1450),(766,1410),(780,1350)]])
B["yan"]=dict(bolge=[[(798,950),(850,925),(910,903),(965,912),(990,948),(1025,1000),(1055,1080),(1035,1145),(995,1175),(1002,1290),(985,1380),(962,1490),(922,1600),(905,1500),(890,1480),(856,1477),(830,1480),(812,1488),(770,1380),(745,1250),(750,1080),(775,985)]],
 ana=[[(985,957),(1025,1000),(1050,1040),(1056,1090),(1040,1135),(1005,1168),(975,1182),(955,1150),(940,1110),(930,1062),(950,1020),(975,985)],[(803,1180),(842,1180),(848,1300),(855,1400),(857,1460),(846,1477),(828,1470),(812,1420),(800,1350),(797,1270)],[(740,1180),(795,1190),(800,1350),(812,1430),(815,1488),(785,1430),(765,1350),(745,1260)]])
B["arka"]=dict(bolge=[[(695,935),(750,913),(800,916),(830,943),(860,1000),(883,1035),(883,1150),(872,1150),(872,1230),(844,1400),(840,1480),(817,1570),(795,1517),(770,1467),(745,1467),(720,1527),(703,1562),(690,1480),(660,1330),(650,1220),(665,1080),(690,980)]],
 ana=[[(825,948),(850,985),(875,1030),(883,1080),(876,1120),(845,1156),(800,1174),(765,1187),(745,1168),(728,1130),(720,1085),(725,1040),(745,1000),(785,965)]])
G={}
for ad,ek,isr in(("on",0,1),("yan",1,1),("arka",0,-1)):
    I,k,y0,y1=resim(ad); s=(y1-y0)/1.853; ay=882 if ad!="yan" else None
    if ad!="yan": cx=float(ay)
    kf=k.astype('f'); bl=lambda x,g:cv2.GaussianBlur(x,(0,0),g)
    dis=ndi.distance_transform_edt(~k,return_indices=True)[1]; J=I[dis[0],dis[1]]
    duz=bl(J*kf,46)/(bl(kf,46)+1e-3); duz=duz[dis[0],dis[1]]; A0_=J/np.maximum(duz,30)*.62; B5=bl(A0_,7); hp=A0_-bl(A0_,2.6); ALB=np.clip(.62+.80*(B5-.62)+1.15*(A0_-B5)+1.5*np.minimum(hp,0)+.5*np.maximum(hp,0),.02,1.25)
    mb=np.max([poli(I.shape,p,ay) for p in B[ad]["bolge"]],0); ma=np.max([poli(I.shape,p,ay) for p in B[ad]["ana"]],0)
    G[ad]=dict(I=ALB.astype('f'),k=k,y1=y1,s=s,mb=mb,ma=ma,ek=ek,isr=isr,h=I.shape[0],w=I.shape[1])
    if ad=="yan":
        km=poli(I.shape,KOL_YAN,None,.1)>.5; G[ad]["kol"]=km; kb=cv2.GaussianBlur(ndi.binary_dilation(km,iterations=7).astype('f'),(0,0),5)
        # elin kapattığı kalça yanı: uyluk liflerinin yukarı devamı (aynalı), gövde yanı: görünen karın-sırt dokusu
        yy,xx=np.indices(I.shape).astype('f'); Y0=1275.; ys_=np.where(yy<Y0,Y0+(Y0-yy)*.55,yy); sol=np.interp(yy[:,0],[900,1000,1100,1200,1275,1500],[772,760,752,748,752,790]); sag=np.interp(yy[:,0],[900,1000,1100,1200,1275,1500],[985,1000,1010,985,988,962])
        so2=np.interp(ys_[:,0],yy[:,0],sol); sa2=np.interp(ys_[:,0],yy[:,0],sag); t=(xx-sol[:,None])/(sag-sol)[:,None]; xs_=so2[:,None]+np.clip(t,.03,.97)*(sa2-so2)[:,None]
        dol_=cv2.remap(ALB.astype('f'),xs_.astype('f'),ys_.astype('f'),cv2.INTER_LINEAR); alt=np.clip((yy-905)/40,0,1); kb2=kb*alt
        G[ad]["Ig"]=(ALB*(1-kb2)+dol_*kb2).astype('f'); G[ad]["kolb"]=kb*(1-alt)
# satır aralıkları
ZN=1900; z_=np.arange(ZN)/1000.
def maske(sec,ek,isr):
    im=np.zeros((ZN,1600),np.uint8); x=800+isr*V[:,ek]*1000; y=V[:,2]*1000; p=np.stack([x,y],1)
    for f in F[sec]: cv2.fillConvexPoly(im,cv2.convexHull(p[f].astype('f')).astype(np.int32),1)
    return im>0
fk=kolA[F].mean(1)>.5
def aral(m,say=None):
    var=m.any(1); a=np.where(var,m.argmax(1),np.nan).astype('f'); c=np.where(var,m.shape[1]-m[:,::-1].argmax(1),np.nan).astype('f'); return a,c
def dol(a,sg=7):
    i=np.where(~np.isnan(a))[0]; a=np.interp(np.arange(len(a)),i,a[i]); return ndi.gaussian_filter1d(a,sg)
def imsat(g,m):   # resim maskesini z satırlarına al (metre*1000)
    M=np.float32([[1,0,0],[0,-1000/g["s"],g["y1"]*1000/g["s"]]]); return cv2.warpAffine(m.astype(np.uint8),M,(g["w"],ZN),flags=cv2.INTER_NEAREST)>0
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
AR={}
for ad in("on","arka"):
    g=G[ad]; K=imsat(g,g["k"]); K[:, :]&=True; mg=maske(~fk,0,g["isr"]); kol=maske(fk,0,g["isr"])
    kz=int(1000*max(V[(abs(V[:,0])<.01)&(V[:,2]>.7),2].min(),0)); lab,n=ndi.label(K); 
    # resimde kol: gövdeden ayrık satırlarda dış parça
    say=np.array([ndi.label(r)[1] for r in K]); kolr=np.zeros_like(K); gov=K.copy()
    for i in np.where(np.arange(ZN)>750)[0]:
        L,n=ndi.label(K[i]); 
        if n<3: continue
        mrk=[abs(np.where(L==q)[0].mean()-882) for q in range(1,n+1)]
        for q in range(1,n+1):
            if mrk[q-1]>110: kolr[i,L==q]=1; gov[i,L==q]=0
    kust=np.where(kolr.any(1))[0].max(); print(ad,"resim koltuk altı z",kust,"ağ kasık",kz)
    out={}
    for yon in(1,-1):   # yon: resim x yönü
        Hm=lambda m,c:(m[:,c:] if yon==1 else m[:,:c][:,::-1])
        mm,ii=Hm(mg,800),Hm(gov,882); ii=ii.copy(); ii[kust:]=0
        a,c=aral(mm); d,e=aral(ii); 
        a=np.where(z_*1000>kz+8,0,a); ik=np.where((Hm(K,882)[:, :3].any(1))&(z_>.8))[0].min(); d=np.where(np.arange(ZN)>ik,0,d); out[("g",yon)]=(dol(a),dol(c),dol(d)*1000/g["s"],dol(e)*1000/g["s"])
        mk,ik_=Hm(kol,800).copy(),Hm(kolr,882); mk[kust:]=0
        a,c=aral(mk); d,e=aral(ik_); out[("k",yon)]=(dol(a),dol(c),dol(d)*1000/g["s"],dol(e)*1000/g["s"])
    AR[ad]=(out,kust/1000)
g=G["yan"]; K=imsat(g,g["k"]&~g["kol"]); Kk=imsat(g,g["kol"]); Kt=imsat(g,g["k"])
# uzak ayağı at: ayak bölgesinde yakın ayak = tabanı en alçak parça
a,c=aral(maske(~fk&(V[F].mean(1)[:,0]>-.02),1,1)); d,e=aral(Kt); kk=aral(Kk)
of=None
ty=np.nanmean((aral(maske(np.ones(len(F),bool),1,1))[0])[300:900]); 
AY=(dol(a),dol(c),dol(d)*1000/g["s"],dol(e)*1000/g["s"]); a,c=aral(maske(fk&(V[F].mean(1)[:,0]>0),1,1)); AK=(dol(a),dol(c),dol(kk[0])*1000/g["s"],dol(kk[1])*1000/g["s"])
print("yan genişlik farkı mm", [(int(q),int(AY[1][q]-AY[0][q]),int(AY[3][q]-AY[2][q])) for q in(300,450,600,750,900,1000,1050,1150,1300)])
def esle(ad,P,kolmu):
    """nokta -> resim pikseli"""
    g=G[ad]; zi=np.clip(P[:,2]*1000,0,ZN-1); al=lambda a:np.interp(zi,np.arange(ZN),a)
    if ad=="yan":
        x=800+P[:,1]*1000; o=[al(q) for q in AY]; u=o[2]+(x-o[0])/np.maximum(o[1]-o[0],1)*(o[3]-o[2])
        o=[al(q) for q in AK]; uk=o[2]+(x-o[0])/np.maximum(o[1]-o[0],1)*(o[3]-o[2]); t=np.clip(kolmu,0,1); u=u*(1-t)+uk*t
        return u*g["s"]/1000,g["y1"]-P[:,2]*g["s"]
    out,kz=AR[ad]; x=g["isr"]*P[:,0]*1000; r=np.empty(len(P))
    for yon in(1,-1):
        m=(x*yon>=0); q=abs(x[m]); zz=zi[m]; f=lambda o:[np.interp(zz,np.arange(ZN),k_) for k_ in o]
        o=f(out[("g",yon)]); tt=(q-o[0])/np.maximum(o[1]-o[0],1); tt=np.where(tt>.86,.86+(tt-.86)*.5,tt); ug=o[2]+tt*(o[3]-o[2]); o=f(out[("k",yon)]); uk=o[2]+(q-o[0])/np.maximum(o[1]-o[0],1)*(o[3]-o[2])
        t=sm(kz-.05,kz+.01,zz/1000); ug=ug*(1-t)+q*t; uk=uk*(1-t)+q*t; k_=np.clip(kolmu[m],0,1); r[m]=yon*(ug*(1-k_)+uk*k_)
    return 882+r*g["s"]/1000,g["y1"]-P[:,2]*g["s"]
# UV taraması
u=np.load("uv.npz"); uv=u["uv"].reshape(-1,4,2)*T; lv=u["loopv"].reshape(-1,4); Pt=np.zeros((T,T,3),'f'); Nt=np.zeros((T,T,3),'f'); Kt_=np.zeros((T,T),'f'); P0t=np.zeros((T,T,3),'f'); V00=D['co'].astype('f'); do=np.zeros((T,T),bool)
for q in range(len(uv)):
    for tr in((0,1,2),(0,2,3)):
        A_,B_,C_=uv[q][list(tr)]; ix=lv[q][list(tr)]; x0,y0=np.floor(np.minimum(np.minimum(A_,B_),C_)).astype(int).clip(0,T-1); x1,y1=np.ceil(np.maximum(np.maximum(A_,B_),C_)).astype(int).clip(0,T-1); de=(B_[1]-C_[1])*(A_[0]-C_[0])+(C_[0]-B_[0])*(A_[1]-C_[1])
        if abs(de)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); l1=((B_[1]-C_[1])*(gx-C_[0])+(C_[0]-B_[0])*(gy-C_[1]))/de; l2=((C_[1]-A_[1])*(gx-C_[0])+(A_[0]-C_[0])*(gy-C_[1]))/de; l3=1-l1-l2; m=(l1>-.01)&(l2>-.01)&(l3>-.01)
        if m.any(): L=np.stack([l1[m],l2[m],l3[m]],1); yy=(gy[m]-.5).astype(int); xx=(gx[m]-.5).astype(int); Pt[yy,xx]=L@V[ix]; P0t[yy,xx]=L@V00[ix]; Nt[yy,xx]=L@N[ix]; Kt_[yy,xx]=L@kolA[ix]; do[yy,xx]=1
ii=np.where(do); P=Pt[ii]; n=Nt[ii]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; km=sm(.35,.65,Kt_[ii]); top=np.zeros(len(P)); R=np.zeros((len(P),3),'f')
for ad in("on","yan","arka"):
    g=G[ad]; PP=P.copy(); 
    if ad=="yan": PP[:,0]=abs(PP[:,0])
    x,y=esle(ad,PP,km); al=lambda a:ndi.map_coordinates(a,[y,x],order=1,mode='nearest'); yo={"on":-n[:,1],"arka":n[:,1],"yan":n[:,0]*np.sign(P[:,0])}[ad]
    w=np.clip(yo+(.12 if ad!="yan" else 0),0,1)**4*(1. if ad!="yan" else 1.25)+1e-7
    if ad=="yan": w=w*np.where(km>.5,1.,1-al(g["kolb"]))*(1-sm(.13,.10,PP[:,2])*0)+1e-7
    ic=al(g["k"].astype('f')); w=w*(.05+ic)
    J_=al(g["I"]) if ad!="yan" else np.where(km>.5,al(g["I"]),al(g["Ig"]))
    R+=w[:,None]*np.stack([J_,al(g["mb"]),al(g["ma"])],1); top+=w
R/=top[:,None]; el=sm(.02,.0,abs(P[:,2]*0+1)) ; R[km>.5,1:]=0
print("dolu",do.mean().round(3))
O=np.zeros((T,T,3),'f'); O[ii]=R; iy=ndi.distance_transform_edt(~do,return_distances=False,return_indices=True); O=O[iy[0],iy[1]]
np.save("tc.npy",O); cv2.imwrite("tc.png",np.hstack([(np.clip(O[::-1,:,i],0,1)*255).astype('u1') for i in range(3)])[::2,::2])
np.savez("tc_p.npz",P0=P0t[ii],P=P.astype("f"),km=km.astype("f"),iy=ii[0].astype("i2"),ix=ii[1].astype("i2"),n=n.astype("f"),V=V.astype("f"),kolA=kolA.astype("f"),F=F)
