# python teslim.py HEDEF_KLASOR : 38-42 numaralı teslim resimleri (t38/son içinden)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; S="t38/son/"; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13)
def ac(p): s=Image.open(p).convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=34,xy=(24,16)): ImageDraw.Draw(i).text(xy,t,font=F(s),fill=(225,230,226)); return i
al=ac("v6_0.png"); bz=ac(S+"buyuk.png"); ka=lambda i,w,h:i.resize((w,h),Image.LANCZOS)
k=lambda i:(lambda z:i.crop((int(190*z),int(20*z),int(1100*z),int(690*z))))(i.width/1280)
w,h=1638,1206; y=Image.new("RGB",(2*w+12,h),(60,60,60)); y.paste(yaz(ka(k(al),w,h),"6 numara (hedef)"),(0,0)); y.paste(yaz(ka(k(bz),w,h),"Bizim figür, yeni"),(w+12,0)); y.save(os.path.join(H,"38 90-90, 6 numarayla yan yana.png"))
g=[ac(S+f) for f in sorted(os.listdir(S)) if f.startswith("gri_")]; print([f for f in sorted(os.listdir(S)) if f.startswith("gri_")],[i.size for i in g])
n=len(g); c=3 if n>4 else n; r=(n+c-1)//c; W,Hh=1100,int(1100*g[0].height/g[0].width); o=Image.new("RGB",(c*W+(c-1)*10,r*Hh+(r-1)*10),(60,60,60))
for i,x in enumerate(g): o.paste(ka(x,W,int(W*x.height/x.width)),((i%c)*(W+10),(i//c)*(Hh+10)))
yaz(o,"Yalnız kas kütlesi: çizgi ve boya yok, üç ayrı ışık").save(os.path.join(H,"39 düz gri, üç ışık.png"))
o=Image.new("RGB",(3*900+20,2*900+10),(60,60,60))
for i,(f,t) in enumerate((("otursag","Oturuş, sağdan"),("otursol","Oturuş, soldan"),("oturarka","Oturuş, arkadan"),("on","Ayakta, önden"),("sag","Ayakta, yandan"),("arka","Ayakta, arkadan"))): o.paste(yaz(ac(S+f"son_{f}.png"),t,28),((i%3)*910,(i//3)*910))
o.save(os.path.join(H,"40 başka açılar.png"))
t=Image.new("RGB",(1170,2532),(8,9,12)); t.paste(ka(k(bz),1170,int(1170*670/910)),(0,420)); t.paste(ka(k(al),1170,int(1170*670/910)),(0,1400)); yaz(t,"Bizim figür, yeni",44,(40,340)); yaz(t,"6 numara (hedef)",44,(40,1320)); t.save(os.path.join(H,"41 telefon boyunda.png"))
e=ac("t38/"+"../yedek_tur34/"+sys.argv[2]) if len(sys.argv)>2 else None
if e: y=Image.new("RGB",(2*w+12,h),(60,60,60)); y.paste(yaz(ka(k(e),w,h),"Önceki (34)"),(0,0)); y.paste(yaz(ka(k(bz),w,h),"Yeni (38)"),(w+12,0)); y.save(os.path.join(H,"42 önceki ve yeni.png"))
bz.save(os.path.join(H,"43 büyük hâli.png"))
