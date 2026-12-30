# python teslim50.py HEDEF : 51-58 numaralı teslim resimleri (tek figür; yeni: son50, önceki: t38/son)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; S="son50/"; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60)
def ac(p): s=Image.open(p).convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=34,xy=(24,16)): ImageDraw.Draw(i).text(xy,t,font=F(s),fill=(225,230,226)); return i
ka=lambda i,w,h:i.resize((w,h),Image.LANCZOS); kr=lambda i,b:(lambda z:i.crop(tuple(int(v*z) for v in b)))(i.width/1280); k=lambda i:kr(i,(190,20,1100,690)); kay=lambda i,ad:i.save(os.path.join(H,ad))
def yan(a,ta,b,tb,ad): w,h=1638,1206; y=Image.new("RGB",(2*w+12,h),AR); y.paste(yaz(ka(k(a),w,h),ta),(0,0)); y.paste(yaz(ka(k(b),w,h),tb),(w+12,0)); kay(y,ad)
def izg(L,ad,s=3): o=Image.new("RGB",(s*910-10,-(-len(L)//s)*910-10),AR); [o.paste(yaz(ac(S+f+".png"),t,28),((i%s)*910,(i//s)*910)) for i,(f,t) in enumerate(L)]; kay(o,ad)
es,on,ye,al=ac("t38/son/buyuk.png"),ac("t38/son/tek.png"),ac(S+"buyuk.png"),ac("v6_0.png")
yan(es,"44 (hedef)",ye,"Yeni tek figür","51 44 ve yeni tek figür.png"); yan(on,"Tek figür, önceki (49 sağ)",ye,"Tek figür, yeni","52 tek figür, önceki ve yeni.png")
w=1200; bol=[((250,490,535,670),"Geriye bükülen baldır ve bilek"),((420,440,690,620),"Uyluk"),((490,560,775,740-10),"Öndeki bilek"),((570,35,730,200),"Yüz")]; R=[]
for b,t in bol:
    h=min(round(w*(b[3]-b[1])/(b[2]-b[0])),900); r=Image.new("RGB",(3*w+20,h+10),AR)
    for n,(i,q) in enumerate(((es,"44"),(on,"önceki"),(ye,"yeni"))): c=ka(kr(i,b),w,round(w*(b[3]-b[1])/(b[2]-b[0]))); r.paste(yaz(c.crop((0,0,w,h)),t+", "+q,30),(n*(w+10),0))
    R.append(r)
o=Image.new("RGB",(3*w+20,sum(r.height for r in R))); y=0
for r in R: o.paste(r,(0,y)); y+=r.height
kay(o,"53 yakından, 44 - önceki - yeni.png")
izg([("on","Ayakta, önden"),("yan","Ayakta, yandan"),("arka","Ayakta, arkadan"),("otursag","Oturuş, sağdan"),("otursol","Oturuş, soldan"),("oturarka","Oturuş, arkadan")],"54 aynı figür, ayakta ve otururken.png")
izg([("r1","Ara duruş 1, önden"),("r1b","Ara duruş 1, arkadan"),("r1y","Ara duruş 1, diz yakından"),("r2","Ara duruş 2, önden"),("r2b","Ara duruş 2, arkadan"),("r2y","Ara duruş 2, diz ve kasık yakından")],"55 ara duruşlar.png")
t=Image.new("RGB",(1170,2532),(8,9,12)); hh=int(1170*670/910); t.paste(ka(k(ye),1170,hh),(0,420)); t.paste(ka(k(al),1170,hh),(0,1400)); yaz(t,"Yeni tek figür",44,(40,340)); yaz(t,"6 numara",44,(40,1320)); kay(t,"56 telefon boyunda.png"); kay(ye,"57 büyük hâli.png")
