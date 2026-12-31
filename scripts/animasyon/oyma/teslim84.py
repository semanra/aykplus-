# python teslim84.py HEDEF : 84-91, önceki | yeni yan yana (e = önceki, y = yeni, l = leğen denemesi)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; os.makedirs(H,exist_ok=True); F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); S="son84/"; K=[("e","Önceki"),("y","Yeni")]
def ac(p): s=Image.open(S+p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; o_=[max(i.height for i in r[k:k+sut]) for k in range(0,len(r),sut)]; o=Image.new("RGB",(sut*(w+10)-10,sum(o_)+10*len(o_)-10),AR); y=0
    for k,h in enumerate(o_): [o.paste(i,(n*(w+10),y)) for n,i in enumerate(r[k*sut:k*sut+sut])]; y+=h+10
    return o
kay=lambda i,ad:(i.save(os.path.join(H,ad)),print(ad,i.size)); P=[("bas","Başlangıç"),("orta","Dizler yukarıda"),("bit","Öbür yan")]
def pay(i): o=Image.new("RGB",(i.width,i.height+70),BG); o.paste(i,(0,70)); return o
def ust(m):   # ayakta: üç yön, önceki|yeni yan yana, altta oturuşlar
    a=izg([(pay(kes(ac(h+"ay"+m+"_"+y),(.08,.02,.92,.98))),"Ayakta, "+u+" · "+a) for y,u in(("on","önden"),("yan","yandan"),("arka","arkadan")) for h,a in K],6,900)
    b=izg([(ac(h+p+m+"_"+y),t+", "+u+" · "+a) for p,t in P for y,u in(("cap","çaprazdan"),("yan","yandan"),("arka","arkadan")) for h,a in K],6,900); b=b.resize((a.width,round(b.height*a.width/b.width)),Image.LANCZOS)
    o=Image.new("RGB",(a.width,a.height+10+b.height),AR); o.paste(a,(0,0)); o.paste(b,(0,a.height+10)); return o
kay(ust("G"),"84 bütün figür, düz gri.png"); kay(ust("C"),"85 bütün figür, çizgili.png")
A=[("f1arka","arkadan"),("f2ic","içten"),("f3dis","dıştan"),("f4on","önden"),("f5alt","alttan"),("f6capraz","çaprazdan")]
kay(izg([(ac(h+"ay"+m+"_"+y),"Ayak "+u+" · "+a) for y,u in A for m in "GC" for h,a in K],4,860),"86 ayakta ayak yakından.png")
B=[("bas","a1","Başlangıç, ön ayak, önden"),("bas","a2","Başlangıç, ön ayak, tabandan"),("bas","a3","Başlangıç, ön ayak, üstten"),("bas","a4","Başlangıç, arka ayak, tabandan"),("bas","a5","Başlangıç, arka ayak, önden"),("orta","a1","Dizler yukarıda, yandan"),("orta","a2","Dizler yukarıda, önden"),("orta","a3","Dizler yukarıda, arkadan")]
kay(izg([(ac(h+p+m+"_"+y),u+" · "+a) for p,y,u in B for m in "GC" for h,a in K],4,860),"87 oturuşlarda ayaklar.png")
L=[("y","Şimdiki"),("l","İndirilmiş")]; V=[("cap","çaprazdan"),("yan","yandan"),("arka","arkadan"),("h4","kalça arkadan"),("h5","kalça çaprazdan"),("h6","kasık")]
kay(izg([(ac(h+"bas"+m+"_"+y),u.capitalize()+" · "+a) for y,u in V for m in "GC" for h,a in L],4,900),"88 başlangıç, leğen denemesi (seçim senin).png")
O=[("k1","yandan"),("k2","yan kıvrım yakından"),("k3","önden"),("k4","kasık yakından"),("k5","arkadan")]
kay(izg([(ac(h+"orta"+m+"_"+y),"Dizler yukarıda, "+u+" · "+a) for y,u in O for m in "GC" for h,a in K],4,900),"89 dizler yukarıda, kasık ve yan kıvrım.png")
C=[("h1","arkadan"),("h2","çapraz arkadan"),("h3","yandan")]
kay(izg([(ac(h+"basC_"+y),"Kalça halkaları, "+u+" · "+a) for y,u in C for h,a in K]+[(ac(h+"ayC_"+y),"Ayak çizgileri, "+u+" · "+a) for y,u in(("f5alt","alttan"),("f2ic","içten")) for h,a in K],2,1200),"90 çizgi düzeltmeleri.png")
def tel(h,a,ad,ay=True):
    t=Image.new("RGB",(1170,2532),(8,9,12)); y=90; R=([("ayC_on","Ayakta",(0,0,1,1))] if ay else [])+[("basC_cap","Başlangıç",(.05,.03,.95,.99)),("ortaC_cap","Dizler yukarıda",(.05,.03,.95,.99))]
    for p,u,k in R: i=kes(ac(h+p),k); i=i.resize((round(i.width*735/i.height),735),Image.LANCZOS); ImageDraw.Draw(t).text((40,y),u+" · "+a,font=F(42),fill=(225,230,226)); t.paste(i,((1170-i.width)//2,y+62)); y+=810
    kay(t,ad)
tel("e","Önceki","91 telefon boyunda, önceki.png"); tel("y","Yeni","91 telefon boyunda, yeni.png")
