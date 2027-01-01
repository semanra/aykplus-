# python teslim111.py HEDEF : 111-115, kol boyu turu, önceki | yeni. Öncekinin bütün figürü son101'den (z = o turun yenisi)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; os.makedirs(H,exist_ok=True); F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); ES="../oyma101/son101/"; S="son111/"
def ac(p): s=Image.open(p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def izg(L,sut,w):
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; o_=[max(i.height for i in r[k:k+sut]) for k in range(0,len(r),sut)]; o=Image.new("RGB",(sut*(w+10)-10,sum(o_)+10*len(o_)-10),AR); y=0
    for k,h in enumerate(o_): [o.paste(i,(n*(w+10),y)) for n,i in enumerate(r[k*sut:k*sut+sut])]; y+=h+10
    return o
kay=lambda i,ad:(i.save(os.path.join(H,ad)),print(ad,i.size))
AD={"bas":"Başlangıç","orta":"Dizler yukarıda","bit":"Öbür yan"}
def ust(m): return izg([(ac(kl+"z"+p+m+"_"+y),AD[p]+", "+u+" · "+a) for p in("bas","orta","bit") for y,u in(("cap","çaprazdan"),("yan","yandan"),("arka","arkadan")) for kl,a in((ES,"Önceki"),(S,"Yeni"))],6,900)
kay(ust("G"),"111 kol boyu, bütün figür, düz gri.png"); kay(ust("C"),"112 kol boyu, bütün figür, çizgili.png")
for no,p in((113,"bas"),(114,"orta")): kay(izg([(ac(S+h+p+m+"_"+y),AD[p]+", "+u+" · "+a) for y,u in(("o1","önden"),("o2","yandan"),("o3","arkadan"),("o4","çapraz arkadan")) for m in "GC" for h,a in(("y","Önceki"),("z","Yeni"))],4,760),f"{no} omuz ve kol yakından, {AD[p].lower()}.png")
t=Image.new("RGB",(1170,2532),(8,9,12)); y=60
for p,v,u in(("bas","cap","Başlangıç"),("bas","arka","Başlangıç, arkadan"),("orta","cap","Dizler yukarıda")):
    for q,(kl,a) in enumerate(((ES,"önceki"),(S,"yeni"))):
        i=kes(ac(kl+"z"+p+"C_"+v),(.16,.03,.90,.99) if v=="cap" else (.13,.03,.87,.99)); i=i.resize((575,round(i.height*575/i.width)),Image.LANCZOS); t.paste(i,(5+q*585,y+64)); ImageDraw.Draw(t).text((20+q*585,y),u+" · "+a,font=F(34),fill=(225,230,226))
    y+=i.height+120
kay(t.crop((0,0,1170,y)),"115 telefon boyunda, önceki ve yeni.png")
