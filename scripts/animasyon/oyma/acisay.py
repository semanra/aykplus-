"""python acisay.py klasor/onek cikti.png : acilar.sh görüntülerini tek sayfaya dizer"""
import sys; from PIL import Image
k,o_=sys.argv[1:3]; o=Image.new("RGB",(2400,1610),(20,22,21))
def ac(p,b=None): x=Image.open(p).convert("RGBA"); i=Image.new("RGB",x.size,(12,14,13)); i.paste(x,(0,0),x); s=x.width/800; return i.crop(tuple(int(q*s) for q in b)) if b else i
for i,n in enumerate(("otursag","otursol","oturarka")): o.paste(ac(k+n+".png").resize((800,800),Image.LANCZOS),(i*800,0))
for i,n in enumerate(("on","sag","sol","arka")): o.paste(ac(k+n+".png",(230,80,570,690)).resize((450,807),Image.LANCZOS),(i*600+75,803))
o.save(o_)
