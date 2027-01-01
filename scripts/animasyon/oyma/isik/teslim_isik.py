"""teslim_isik.py HEDEF c|d : ışıksız | ışıklı sayfalar (c = 90/90 mor, d = squat turkuaz)"""
import sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont; from isik9 import isik
H,tur=sys.argv[1:3]; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); rd=lambda p:cv2.cvtColor(cv2.imread(p,-1),cv2.COLOR_BGRA2RGBA)
def cift(x,r): a=rd(f"r/{x}.png"); b=Image.new("RGB",(a.shape[1],a.shape[0]),BG); i=Image.fromarray(a); b.paste(i,(0,0),i); return b,Image.fromarray(isik(a,rd(f"r/m_{x}.png"),r))
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; h=[max(i.height for i in r[k:k+sut]) for k in range(0,len(r),sut)]; o=Image.new("RGB",(sut*(w+10)-10,sum(h)+10*len(h)-10),AR); y=0
    for k,hh in enumerate(h): [o.paste(i,(n*(w+10),y)) for n,i in enumerate(r[k*sut:k*sut+sut])]; y+=hh+10
    return o
def tel(sat,r,kes):
    o=Image.new("RGB",(1170,2532),(8,9,12)); d=ImageDraw.Draw(o); y=40
    for x,t in sat:
        for q,i in enumerate(cift(x,r)): k=kes(x); i=i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height))); i=i.resize((580,round(i.height*580/i.width)),Image.LANCZOS); o.paste(i,(q*590,y+54)); d.text((16+q*590,y),t+(" · ışıklı" if q else " · ışıksız"),font=F(32),fill=(225,230,226))
        y+=i.height+80
    return o.crop((0,0,1170,min(y,2532)))
kay=lambda i,a:(i.save(os.path.join(H,a)),print(a,i.size))
L=lambda P,V,r:[(i,f"{pa}, {va} · {'ışıklı' if q else 'ışıksız'}") for p,pa in P for v,va in V for q,i in enumerate(cift(p+"_"+v,r))]
if tur=="c":
    P=[("cbas","Başlangıç, sol bacak önde"),("corta","Dizler yukarıda"),("cbit","Öbür yan, sağ bacak önde")]; kay(izg(L(P,[("on","önden çapraz"),("ar","arkadan çapraz")],"mor"),4,1000),"119 mor ışık, 90-90 esneme.png"); kay(izg(L(P,[("ya","kalça yakından")],"mor"),2,900),"120 mor ışık, kalça yakından.png")
    kay(tel([(p+"_"+v,a) for p,a in(("cbas","Başlangıç"),("corta","Dizler yukarıda"),("cbit","Öbür yan")) for v in("ar",)]+[("cbas_on","Başlangıç, önden")],"mor",lambda x:(.16,.06,.90,.92)),"121 mor ışık, telefon boyunda.png")
else:
    P=[("dust","Ayakta"),("dalt","Altta")]; kay(izg(L(P,[("on","önden çapraz"),("ar","arkadan çapraz")],"turkuaz"),4,1000),"123 turkuaz ışık, squat.png"); kay(izg(L(P[1:],[("y1","uyluk ve diz, yandan"),("y2","iç uyluk, önden"),("y3","kalça, arkadan")],"turkuaz"),2,1000),"124 turkuaz ışık, squat yakından.png")
    kay(tel([("dust_on","Ayakta"),("dalt_on","Altta"),("dalt_ar","Altta, arkadan")],"turkuaz",lambda x:(.1,.05,.9,.90)),"125 turkuaz ışık, telefon boyunda.png")
