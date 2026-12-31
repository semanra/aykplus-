# python teslim93.py HEDEF : 93-99, önceki | yeni. y / l = önceki, z = yeni (l = indirilmiş başlangıç, 88)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; os.makedirs(H,exist_ok=True); F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); S="son93/"
E={"ay":"yay","orta":"yorta","bas":"lbas","bit":"lbit"}
def ac(p): s=Image.open(S+p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def pay(i): o=Image.new("RGB",(i.width,i.height+70),BG); o.paste(i,(0,70)); return o
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; o_=[max(i.height for i in r[k:k+sut]) for k in range(0,len(r),sut)]; o=Image.new("RGB",(sut*(w+10)-10,sum(o_)+10*len(o_)-10),AR); y=0
    for k,h in enumerate(o_): [o.paste(i,(n*(w+10),y)) for n,i in enumerate(r[k*sut:k*sut+sut])]; y+=h+10
    return o
kay=lambda i,ad:(i.save(os.path.join(H,ad)),print(ad,i.size)); K=lambda p:((E[p],"Önceki"),("z"+p,"Yeni"))
AD={"bas":"Başlangıç (indirilmiş)","orta":"Dizler yukarıda","bit":"Öbür yan"}
def ust(m):
    a=izg([(pay(kes(ac(h+m+"_"+y),(.08,.02,.92,.98))),"Ayakta, "+u+" · "+a) for y,u in(("on","önden"),("yan","yandan"),("arka","arkadan")) for h,a in K("ay")],6,900)
    b=izg([(ac(h+m+"_"+y),AD[p]+", "+u+" · "+a) for p in("bas","orta","bit") for y,u in(("cap","çaprazdan"),("yan","yandan"),("arka","arkadan")) for h,a in K(p)],6,900)
    o=Image.new("RGB",(a.width,a.height+10+b.height),AR); o.paste(a,(0,0)); o.paste(b,(0,a.height+10)); return o
def dort(p,V,on,w=880): return [(ac(h+m+"_"+y),on+u+" · "+a) for y,u in V for m in "GC" for h,a in K(p)]
kay(ust("G"),"93 bütün figür, düz gri.png"); kay(ust("C"),"94 bütün figür, çizgili.png")
kay(izg(dort("ay",[("f1arka","arkadan"),("f3dis","dıştan"),("f4on","önden"),("f5alt","alttan"),("f6capraz","çaprazdan")],"Ayak ")+dort("bas",[("a2","tabandan"),("a1","önden"),("a4","arka ayak")],"Başlangıç, ")+dort("orta",[("a1","yandan"),("a3","arkadan")],"Dizler yukarıda, "),4,880),"95 ayak ve bilek yakından.png")
kay(izg(dort("ay",[("k1on","önden"),("k2alt","önden, alttan"),("k3arka","arkadan")],"Ayakta kasık, ")+dort("orta",[("k3","önden"),("k4","yakından"),("k6","çok yakından")],"Dizler yukarıda kasık, "),4,880),"96 kasık yakından.png")
kay(izg(dort("ay",[("b1arka","arkadan"),("b2cap","çapraz arkadan"),("b4oncap","çapraz önden")],"Bel, ayakta, ")+dort("orta",[("k5","arkadan"),("k1","yandan")],"Bel, dizler yukarıda, "),4,880),"97 bel yakından.png")
kay(izg(dort("bas",[("h1","arkadan"),("h8","alçaktan"),("h5","çapraz arkadan"),("h2","öbür çapraz"),("h3","yandan"),("h7","öbür yandan"),("h6","kasık")],"Başlangıç kalçası, "),4,880),"98 başlangıç kalçası yakından.png")
for q,a in((0,"önceki"),(1,"yeni")):
    t=Image.new("RGB",(1170,2532),(8,9,12)); y=90
    for p,v,u,k in(("ay","on","Ayakta",(0,0,1,1)),("bas","cap","Başlangıç",(.05,.03,.95,.99)),("orta","cap","Dizler yukarıda",(.05,.03,.95,.99))): i=kes(ac(K(p)[q][0]+"C_"+v),k); i=i.resize((round(i.width*735/i.height),735),Image.LANCZOS); ImageDraw.Draw(t).text((40,y),u+" · "+a.capitalize(),font=F(42),fill=(225,230,226)); t.paste(i,((1170-i.width)//2,y+62)); y+=810
    kay(t,f"99 telefon boyunda, {a}.png")
