# python teslim.py HEDEF_KLASOR : 44-49 numaralı teslim resimleri (yeni: t38/son, önceki 38: t38/once)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; S="t38/son/"; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13)
def ac(p): s=Image.open(p).convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=34,xy=(24,16)): ImageDraw.Draw(i).text(xy,t,font=F(s),fill=(225,230,226)); return i
def yan(a,ta,b,tb,ad): w,h=1638,1206; y=Image.new("RGB",(2*w+12,h),(60,60,60)); y.paste(yaz(ka(k(a),w,h),ta),(0,0)); y.paste(yaz(ka(k(b),w,h),tb),(w+12,0)); y.save(os.path.join(H,ad))
ka=lambda i,w,h:i.resize((w,h),Image.LANCZOS); k=lambda i:(lambda z:i.crop((int(190*z),int(20*z),int(1100*z),int(690*z))))(i.width/1280)
al,bz,es=ac("v6_0.png"),ac(S+"buyuk.png"),ac("t38/once/buyuk.png")
yan(al,"6 numara (hedef)",bz,"Bizim figür, yeni","44 90-90, 6 numarayla yan yana.png"); yan(es,"Önceki (38)",bz,"Yeni (44)","45 önceki (38) ve yeni.png")
o=Image.new("RGB",(3*1000+20,1160),(60,60,60)); kg=lambda i:i.crop((160,20,1120,700)) if i.width==1280 else k(i)
for i,f in enumerate(("on","ust","yan")): o.paste(ka(kg(ac(S+f"gri_{f}.png")),1000,708).crop((0,0,1000,708)),(i*1010,60))
o=o.crop((0,0,3020,768)); ImageDraw.Draw(o).rectangle((0,0,3020,60),fill=BG); yaz(o,"Yalnız kas kütlesi: çizgi ve boya yok, üç ayrı ışık",32,(24,8)); o.save(os.path.join(H,"46 düz gri, üç ışık.png"))
o=Image.new("RGB",(3*900+20,2*900+10),(60,60,60))
for i,(f,t) in enumerate((("otursag","Oturuş, sağdan"),("otursol","Oturuş, soldan"),("oturarka","Oturuş, arkadan"),("on","Ayakta, önden"),("sag","Ayakta, yandan"),("arka","Ayakta, arkadan"))): o.paste(yaz(ac(S+f"son_{f}.png"),t,28),((i%3)*910,(i//3)*910))
o.save(os.path.join(H,"47 başka açılar.png"))
t=Image.new("RGB",(1170,2532),(8,9,12)); hh=int(1170*670/910); t.paste(ka(k(bz),1170,hh),(0,420)); t.paste(ka(k(al),1170,hh),(0,1400)); yaz(t,"Bizim figür, yeni",44,(40,340)); yaz(t,"6 numara (hedef)",44,(40,1320)); t.save(os.path.join(H,"48 telefon boyunda.png"))
yan(bz,"Yalnız bu kare için hazırlanan (44)",ac(S+"tek.png"),"Video için tek figür, aynı oturuş","49 video için tek figür denemesi.png"); bz.save(os.path.join(H,"50 büyük hâli.png"))
