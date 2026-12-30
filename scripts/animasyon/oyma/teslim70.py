# python teslim70.py HEDEF : 69-75, oturuş düzeltmeleri
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); S="son70/"
def ac(p): s=Image.open(S+p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; h=max(i.height for i in r); o=Image.new("RGB",(sut*(w+10)-10,-(-len(r)//sut)*(h+10)-10),AR); [o.paste(i,((n%sut)*(w+10),(n//sut)*(h+10))) for n,i in enumerate(r)]; return o
kay=lambda i,ad:i.save(os.path.join(H,ad)); P=[("bas","1 Başlangıç"),("orta","2 Orta an"),("bit","3 Öbür yan")]; Y=[("on","önden"),("cap","çaprazdan"),("yan","yandan"),("arka","arkadan")]
kay(izg([(ac(p+"_"+y),t+", "+u) for y,u in Y for p,t in P],3,1000),"69 90-90 üç poz, çizgili.png")
kay(izg([(ac(p+"G_"+y),t+", "+u) for y,u in Y for p,t in P],3,1000),"70 90-90 üç poz, düz gri.png")
L=[]
for k,t in(("kalca","Kalça"),("kasik","Kasık"),("kasik2","Kasık, öbür yandan"),("diz","Diz arkası")): L+=[(ac("e_"+k),t+", önceki"),(ac("y_"+k),t+", yeni")]
kay(izg(L,2,950),"71 başlangıç yakından, önceki ve yeni.png"); L=[]
for k,t in(("okalca","Kalça"),("okasik","Kasık"),("odiz","Diz arkası"),("otopuk","Topuk")): L+=[(ac("e_"+k),t+", önceki"),(ac("y_"+k),t+", yeni")]
kay(izg(L,2,950),"72 orta an yakından, önceki ve yeni.png")
A=(.06,.01,.94,.96); L=[]
for k,t in(("aon","Önden"),("ayan","Yandan"),("aarka","Arkadan")): L+=[(kes(ac("e_"+k),A),t+", önceki"),(kes(ac("y_"+k),A),t+", yeni")]
kay(izg(L,2,900),"73 ayakta, önceki ve yeni.png")
kay(izg([(ac("e_atopuk"),"Topuk, önceki"),(ac("y_atopuk"),"Topuk, yeni"),(ac("e_akalca"),"Yan kalça, önceki"),(ac("y_akalca"),"Yan kalça, yeni")],2,950),"73b ayakta topuk ve yan kalça.png")
t=Image.new("RGB",(1170,2532),(8,9,12)); y=90
for p,ad in P: i=kes(ac(p+"_on"),(.05,.03,.95,.99)); i=i.resize((1100,round(i.height*1100/i.width))); i=i.crop((0,0,1100,735)) if i.height<735 else i.resize((round(i.width*735/i.height),735),Image.LANCZOS); ImageDraw.Draw(t).text((40,y),ad,font=F(42),fill=(225,230,226)); t.paste(i,((1170-i.width)//2,y+62)); y+=810
kay(t,"74 telefon boyunda.png")
# üstten el, ayak, kaba et yerleri
D=np.load("D_0_B.npz")["P"]; W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; W=W["W"]; o=Image.new("RGB",(3*900+20,1180),AR); R=dict(el=(90,170,255),ayak=(80,220,140),kalca=(255,170,80)); X=[]
for n,(p,t) in enumerate(P):
    im=Image.new("RGB",(900,1180),(14,17,16)); d=ImageDraw.Draw(im); Q=np.load(f"B_{p}.npz")["P"]; c=lambda a:np.c_[450+a[:,0]*640,470-a[:,1]*640].astype(int); a=np.asarray(im).copy(); q=c(Q[::3]); ok=(q>0).all(1)&(q[:,0]<900)&(q[:,1]<1180); a[q[ok,1],q[ok,0]]=(48,54,52)
    kb=(D[:,2]>.8)&(D[:,2]<1.12)&(D[:,1]>-.03)&(abs(D[:,0])<.21)&(W[:,ad.index("elL")]+W[:,ad.index("elR")]<.1); M=dict(el=(W[:,ad.index("elL")]>.6)|(W[:,ad.index("elR")]>.6),ayak=D[:,2]<.13,kalca=kb)
    for k,m in M.items(): q=c(Q[m&((Q[:,2]<.030) if k!="el" else True)]); q=q[(q>0).all(1)&(q[:,0]<899)&(q[:,1]<1179)]; [a.__setitem__((q[:,1]+e,q[:,0]+f),R[k]) for e in(0,1) for f in(0,1)]
    im=Image.fromarray(a); d=ImageDraw.Draw(im); d.text((24,14),t+", üstten",font=F(34),fill=(230,235,232)); tp=(D[:,2]<.06)&(D[:,1]>.03)
    for g in(1,-1): z=c(Q[tp&(D[:,0]*g>0)].mean(0)[None])[0]; d.ellipse((*(z-9),*(z+9)),outline=(255,90,90),width=4)
    o.paste(im,(n*910,0))
d=ImageDraw.Draw(o)
for i,(k,t) in enumerate((("el","Eller"),("ayak","Ayağın yere değen yeri"),("kalca","Kaba etin yere değen yeri"))): d.rectangle((24+i*430,1120,54+i*430,1150),fill=R[k]); d.text((66+i*430,1110),t,font=F(32),fill=(225,230,226))
d.ellipse((1330,1122,1356,1148),outline=(255,90,90),width=4); d.text((1370,1110),"Topuk merkezi",font=F(32),fill=(225,230,226)); kay(o,"75 el ve ayak yerleri, üstten.png")
