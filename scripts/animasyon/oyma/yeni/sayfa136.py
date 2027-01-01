"""sayfa136.py HEDEF [0,3,4] : turkuaz kademeleri yan yana (3 an x 3 kademe), telefon boyu, uygulama çizimi"""
import sys; from filmkur import *; from aciciz import FT,BG; from PIL import ImageDraw
AK=(232,237,234); GR=(190,198,193); w,h=620,640; n,ph=3,250
def kes(im): W,H=im.size; q=min(W,H*w/h)*.90; x=(W-q)*.45; y=(H-q*h/w)*.55; return im.crop((round(x),round(y),round(x+q),round(y+q*h/w)))
G={}; KL=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '0,1,2').split(',')]; AD={0:'Şimdiki (133)',1:'Bir kademe sakin',2:'İki kademe sakin',3:'Bir kademe parlak',4:'İki kademe parlak'}
for a in("sc1","sc2","sc3"):
    f=[np.array(Image.open(f"y/asama/{p}{a}.png").convert("RGBA")) for p in("","m_")]
    for k in KL: G[a,k]=kes(Image.fromarray(isik(*f,"turkuaz",kad=k)))
sol=170; W=sol+3*w+760; H=130+3*h+90+ph+40; o=Image.new("RGB",(W,H),BG); D=ImageDraw.Draw(o); D.text((28,18),"Turkuaz ışık: üç kademe",font=FT(40,1),fill=AK)
for k,t in enumerate(AD[q] for q in KL):
    D.text((sol+k*w+20,82),t,font=FT(30,1),fill=AK)
    for j,a in enumerate(("sc1","sc2","sc3")): o.paste(G[a,KL[k]].resize((w,h),Image.LANCZOS),(sol+k*w,130+j*h)); pw=int(ph*w/h*.82); o.paste(G[a,KL[k]].resize((pw,round(pw*h/w)),Image.LANCZOS),(sol+k*w+j*(pw+4),130+3*h+70))
for j,t in enumerate(("Ayakta","Orta","En alt")): D.text((24,130+j*h+h//2),t,font=FT(30,1),fill=AK)
D.text((24,130+3*h+70+80),"Telefon\nboyu",font=FT(28,1),fill=AK)
a=Image.open("../tur128/app_44.png").convert("RGBA"); z=Image.new("RGBA",a.size,(0,0,0,255)); z.alpha_composite(a); a=z.convert("RGB"); x=sol+3*w+30; a=a.resize((700,round(a.height*700/a.width)),Image.LANCZOS); D.text((x,82),"Uygulamanın kendi çizimi",font=FT(30,1),fill=AK); o.paste(a,(x,130))
yk=[]
for k in range(3):
    f=[np.array(Image.open(f"y/asama/{p}sc3.png").convert("RGBA")) for p in("","m_")]; im=Image.fromarray(isik(*f,"turkuaz",kad=KL[k])); A=f[1][...,0]*(f[1][...,3]>0); yy,xx=np.where(A>40); m=30; b=(xx.min()-m,yy.min()-m,xx.max()+m,yy.max()+m); im=im.crop(tuple(int(v) for v in b)); im=im.resize((700,round(im.height*700/im.width)),Image.LANCZOS); yk.append(im)
yb=130+a.height+30
for k,im in enumerate(yk): D.text((x,yb),f"En alt, yakından: {AD[KL[k]].lower().replace('i̇','i')}",font=FT(26,1),fill=AK); o.paste(im,(x,yb+38)); yb+=im.height+62
s=a.resize((330,round(a.height*330/700)),Image.LANCZOS); o.paste(s,(x,130+3*h+70)); o.save(sys.argv[1]); o.resize((o.width//2,o.height//2),Image.LANCZOS).save("g/s136.png"); print(o.size)
