# python teslim_sec.py HEDEF : 58-62, irilik seçenekleri A / B / C yan yana (sec/)
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); AD={"A":"A, şimdiki hâl","B":"B, hafif iri","C":"C, belirgin iri"}
def ac(p): s=Image.open("sec/"+p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=34,xy=(22,14)): ImageDraw.Draw(i).text(xy,t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop(tuple(round(v*(i.width if n%2==0 else i.height)) for n,v in enumerate(k)))
def sat(on,k,ek="",w=None): r=[yaz(kes(ac(on+"_"+e),k),AD[e]+ek) for e in "ABC"]; w=w or r[0].width; r=[x.resize((w,round(x.height*w/x.width)),Image.LANCZOS) for x in r]; o=Image.new("RGB",(3*w+20,r[0].height),AR); [o.paste(x,(n*(w+10),0)) for n,x in enumerate(r)]; return o
def ust(L):
    o=Image.new("RGB",(max(x.width for x in L),sum(x.height for x in L)+10*(len(L)-1)),AR); y=0
    for x in L: o.paste(x,(0,y)); y+=x.height+10
    return o
A_=(.08,.01,.92,.96); O_=(.19,.05,.75,.98); w=896; kay=lambda i,ad:i.save(os.path.join(H,ad))
kay(sat("on",A_,", önden"),"58 irilik seçimi, ayakta önden.png")
kay(ust([sat("yan",(.2,.01,.8,.96),", yandan",756),sat("arka",A_,", arkadan",756)]),"59 irilik seçimi, yandan ve arkadan.png")
kay(sat("otur",O_,", 90/90",w),"60 irilik seçimi, 90-90 oturuş.png")
kay(ust([sat("gon",A_,", düz gri",w),sat("got",O_,", düz gri",w)]),"61 irilik seçimi, düz gri.png")
t=Image.new("RGB",(1170,2532),(8,9,12)); y=110
for e in "ABC":
    yaz(t,AD[e],42,(36,y)); a=kes(ac("on_"+e),A_); a=a.resize((round(a.width*690/a.height),690),Image.LANCZOS); b=kes(ac("otur_"+e),O_); wb=1170-a.width-10; b=b.resize((wb,round(b.height*wb/b.width)),Image.LANCZOS); t.paste(a,(0,y+62)); t.paste(b,(a.width+10,y+62+(690-b.height)//2)); y+=800
kay(t,"62 irilik seçimi, telefon boyunda.png")
