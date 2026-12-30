"""python yanyana.py cikti a.png b.png x0,y0,x1,y1 ... : iki kareden aynı kırpmalar (1280x720 piksel), satır satır"""
import sys; from PIL import Image
o,a,b=sys.argv[1:4]; K=[tuple(map(int,k.split(","))) for k in sys.argv[4:]]; w=1150; R=[]
def ac(p): i=Image.open(p).convert("RGBA"); z=Image.new("RGB",i.size,(12,14,13)); z.paste(i,(0,0),i); return z
A,B=ac(a),ac(b)
for k in K:
    h=round(w*(k[3]-k[1])/(k[2]-k[0])); r=Image.new("RGB",(2*w+8,h+8))
    for n,i in enumerate((A,B)): z=i.width/1280; r.paste(i.crop(tuple(int(v*z) for v in k)).resize((w,h),3),(n*(w+8),0))
    R.append(r)
S=Image.new("RGB",(2*w+8,sum(r.height for r in R))); y=0
for r in R: S.paste(r,(0,y)); y+=r.height
S.save(o)
