# python teslim76.py HEDEF [harfler=eoa] : 76-82, kalça ve kasık: eski | Opus | Astra yan yana
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; K=[(h,dict(e="Eski (63–68)",o="Opus",a="Astra")[h]) for h in (sys.argv[2] if len(sys.argv)>2 else "eoa")]; os.makedirs(H,exist_ok=True); F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); S="son76/"
def ac(p): s=Image.open(S+p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; h=max(i.height for i in r); o=Image.new("RGB",(sut*(w+10)-10,-(-len(r)//sut)*(h+10)-10),AR); [o.paste(i,((n%sut)*(w+10),(n//sut)*(h+10))) for n,i in enumerate(r)]; return o
kay=lambda i,ad:i.save(os.path.join(H,ad)); P=[("bas","Başlangıç"),("orta","Dizler yukarıda"),("bit","Öbür yan")]; n=len(K); w=1000 if n==3 else 1200
for c,ad in(("G","76 üç duruş, düz gri"),("C","77 üç duruş, çizgili")): kay(izg([(ac(h+p+c+"_"+y),t+", "+u+" · "+a) for p,t in P for y,u in(("arka","arkadan"),("cap","çaprazdan")) for h,a in K],n,w),ad+".png")
B=[("y1arka","arkadan"),("y2capraz","çapraz arkadan"),("y3yan","yandan"),("y4yanR","öbür yandan"),("y5kasik","kasık"),("y6kasikc","kasık, çapraz")]; O=[("y1arka","arkadan"),("y2capraz","çapraz arkadan"),("y3yan","yandan"),("y4oncapraz","çapraz önden"),("y5kasik","kasık"),("y6kasikc","kasık, üstten")]
kay(izg([(ac(h+"basG_"+y),"Başlangıç, "+u+" · "+a) for y,u in B for h,a in K],n,w),"78 başlangıç yakından, düz gri.png"); kay(izg([(ac(h+"ortaG_"+y),"Dizler yukarıda, "+u+" · "+a) for y,u in O for h,a in K],n,w),"79 dizler yukarıda yakından, düz gri.png")
kay(izg([(ac(h+"basC_"+y),"Başlangıç, "+u+" · "+a) for y,u in(B[0],B[2],B[4]) for h,a in K]+[(ac(h+"ortaC_"+y),"Dizler yukarıda, "+u+" · "+a) for y,u in(O[0],O[2],O[4]) for h,a in K],n,w),"80 yakından, çizgili.png")
if os.path.exists(S+"ayaktaC_on.png"): kay(izg([(ac("ayaktaC_"+y),"Ayakta, "+u+" (üçünde de aynı)") for y,u in(("on","önden"),("yan","yandan"),("arka","arkadan"))],3,900),"81 ayakta, değişmedi.png")
for h,a in K:
    t=Image.new("RGB",(1170,2532),(8,9,12)); y=90
    for p,ad in P: i=kes(ac(h+p+"C_arka" if p!="orta" else h+p+"C_cap"),(.05,.03,.95,.99)); i=i.resize((round(i.width*735/i.height),735),Image.LANCZOS); ImageDraw.Draw(t).text((40,y),ad+" · "+a,font=F(42),fill=(225,230,226)); t.paste(i,((1170-i.width)//2,y+62)); y+=810
    kay(t,f"82 telefon boyunda, {a.split()[0]}.png")
