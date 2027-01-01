"""harita.py HEDEF : kas haritası. Her kas ayrı renk (1. resim), uygulamanın 13 grubu ayrı renk (2. resim); önden, yandan, arkadan + numaralı ad listesi"""
import numpy as np,cv2,sys,os; from PIL import Image,ImageDraw,ImageFont; import importlib.util as u
s=u.spec_from_file_location("tohum","tohum.py"); t=u.module_from_spec(s); s.loader.exec_module(t); KAS=t.KAS; F=lambda s_,b=0:ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if b else "")+".ttf",s_); H=sys.argv[1]; BG=(12,14,13)
GR=["Göğüs","Sırt","Omuz","Ön Bacak","Arka Bacak & Kalça","Kalf","Biceps","Triceps","Karın","Ön Kol","Boyun","İç Bacak","Kaval"]; GC=["e4572e","2a9d8f","f9a03f","80ed99","ff5d8f","00b4d8","3ddc97","4d9de0","ffd6a5","9b6fe0","bdb2ff","ffe66d","c0ca33"]
hx=lambda h:[int(h[i:i+2],16)/255 for i in(0,2,4)]
def kat(renk,numara,ad,bas):
    ims=[]
    for v,bb in(("on","Önden"),("cap","Çaprazdan"),("yan","Yandan"),("arka","Arkadan")):
        im=cv2.cvtColor(cv2.imread(f"r/ay_{v}.png",-1),cv2.COLOR_BGRA2RGBA).astype(float)/255; ma=cv2.imread(f"r/m_ay_{v}.png",-1).astype(float)/255; A=im[...,3:]; f=im[...,:3]*A+np.array(BG)/255*(1-A); q=ma[...,2]*40; k=np.round(q).astype(int); ok=(abs(q-k)<.2)&(ma[...,3]>.9)&(ma[...,0]>.9); k=np.where(ok,k,0)
        # geçiş pikselleri: en yakın sağlam pikselin numarası
        boz=(~ok)&(ma[...,3]>.5)&(ma[...,0]>.5); _,l=cv2.distanceTransformWithLabels(np.where(ok,0,1).astype("u1"),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); tab=np.zeros(l.max()+1,int); tab[l[ok]]=k[ok]; k=np.where(boz,tab[l],k)
        C=np.zeros(k.shape+(3,)); W=(k>0).astype(float); [C.__setitem__(k==n,c) for n,c in renk.items()]; C=cv2.GaussianBlur(C*W[...,None],(0,0),1.2)/np.maximum(cv2.GaussianBlur(W,(0,0),1.2),1e-3)[...,None]; w=cv2.GaussianBlur(W,(0,0),1.)*(k>0); g=f.mean(2)
        bo=np.clip(C*(g[...,None]*1.45)**1.1+np.maximum(g-.62,0)[...,None]*.6,0,1); o=Image.fromarray((np.clip(f*(1-w[...,None])+bo*w[...,None],0,1)*255).astype("u1")); d=ImageDraw.Draw(o)
        for n in numara:
            m=np.isin(k,numara[n]).astype("u1"); c,lb,st,_=cv2.connectedComponentsWithStats(m); yer=[]
            for i in sorted(range(1,c),key=lambda i:-st[i,4])[:2]:
                if st[i,4]<260: continue
                D=cv2.distanceTransform((lb==i).astype("u1"),cv2.DIST_L2,5); y,x=np.unravel_index(D.argmax(),D.shape); yer.append((x,y,D.max()))
            if v=="on" and len(yer)>1: yer=[max(yer)]          # önden: yalnız bir yan numaralanır
            if v=="arka" and len(yer)>1: yer=[max(yer)]
            for x,y,r in yer[:1]: s_=17; b=d.textbbox((x,y),str(n),font=F(s_,1),anchor="mm"); d.rounded_rectangle((b[0]-4,b[1]-3,b[2]+4,b[3]+3),5,fill=(10,12,12)); d.text((x,y),str(n),font=F(s_,1),fill=(245,248,246),anchor="mm")
        o=o.crop((90,40,910,1660)); ImageDraw.Draw(o).text((20,8),bb,font=F(30),fill=(225,230,226)); ims.append(o)
    w=sum(i.width for i in ims); o=Image.new("RGB",(w+760,1720),BG); x=0
    for i in ims: o.paste(i,(x,90)); x+=i.width
    d=ImageDraw.Draw(o); d.text((24,20),bas,font=F(42,1),fill=(235,240,236)); return o,d,x+20
def kutu(d,x,y,h): d.rounded_rectangle((x,y+4,x+30,y+30),6,fill=tuple(int(c*255) for c in hx(h)))
if len(sys.argv)>2:
    o,d,x=kat({n:hx(h) for n,_,_,h in KAS},{n:[n] for n,*_ in KAS},0,"Kas haritası: her kas ayrı renk (sağ ve sol ayrı kayıtlı)"); y=96
    for g in GR:
        d.text((x,y),g,font=F(25,1),fill=(31,209,193)); y+=33
        for n,a,gg,h in KAS:
            if gg==g: kutu(d,x+8,y,h); d.text((x+52,y),f"{n}  {a}",font=F(23),fill=(225,230,226)); y+=33
        y+=5
    d.text((x,y+4),"Gri: kemik, kiriş, yüz, el, ayak",font=F(22),fill=(150,158,154)); o.save(os.path.join(H,"117 kas haritası, tek tek.png")); print(o.size,y)
o,d,x=kat({n:hx(GC[GR.index(g)]) for n,_,g,_ in KAS},{i+1:[n for n,_,g,_ in KAS if g==G] for i,G in enumerate(GR)},0,"Kas haritası: uygulamanın 13 grubu"); y=110
for i,(g,h) in enumerate(zip(GR,GC)): kutu(d,x+8,y,h); d.text((x+52,y-4),f"{i+1}  {g}",font=F(28,1),fill=(235,240,236)); L=", ".join(a.split(" (")[0] for _,a,gg,_ in KAS if gg==g); d.text((x+52,y+32),L if len(L)<62 else L[:L.rfind(",",0,62)+1]+"\n"+L[L.rfind(",",0,62)+2:],font=F(20),fill=(165,173,169)); y+=112
d.text((x,y+4),"Gri: kemik, kiriş, yüz, el, ayak",font=F(22),fill=(150,158,154)); o.save(os.path.join(H,"118 kas haritası, uygulama grupları.png"))
