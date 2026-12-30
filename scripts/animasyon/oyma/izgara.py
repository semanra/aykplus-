"""python izgara.py cikti y0 y1 x0 x1 a.png ... : aynı kırpma, piksel cetvelli yan yana"""
import sys; from PIL import Image,ImageDraw
o,y0,y1,x0,x1=sys.argv[1],*map(int,sys.argv[2:6]); R=[]
for p in sys.argv[6:]:
    i=Image.open(p).convert("RGBA"); b=Image.new("RGB",i.size,(12,14,13)); b.paste(i,(0,0),i); b=b.crop((x0,y0,x1,y1)); d=ImageDraw.Draw(b); b=b.resize(((x1-x0)*3//2,(y1-y0)*3//2),3); d=ImageDraw.Draw(b)
    for x in range(-(-x0//50)*50,x1,50): X=(x-x0)*3//2; d.line((X,0,X,b.height),fill=(70,70,30)); d.text((X+2,2),str(x),fill=(255,220,0))
    for y in range(-(-y0//50)*50,y1,50): Y=(y-y0)*3//2; d.line((0,Y,b.width,Y),fill=(70,70,30)); d.text((2,Y+1),str(y),fill=(255,220,0))
    d.text((40,20),p,fill=(0,255,255)); R.append(b)
S=Image.new("RGB",(sum(r.width+6 for r in R),R[0].height)); x=0
for r in R: S.paste(r,(x,0)); x+=r.width+6
S.save(o); print(S.size)
