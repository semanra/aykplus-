"""python sayfa.py cikti.png sutun genislik a.png b.png ... : görüntüleri koyu zeminde etiketli tek sayfaya dizer ('6' = 6 numaranın karesi)"""
import sys,os; from PIL import Image,ImageDraw,ImageFont
o,s,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=[]
for p in sys.argv[4:]:
    if p=="6": i=Image.open("v6_0.png").convert("RGB")
    else: x=Image.open(p).convert("RGBA"); i=Image.new("RGB",x.size,(12,14,13)); i.paste(x,(0,0),x)
    i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS); ImageDraw.Draw(i).text((10,8),os.path.basename(p)[:-4] or "6 numara",fill=(255,210,0),font=ImageFont.truetype("arial.ttf",22)); R.append(i)
sat=[R[k:k+s] for k in range(0,len(R),s)]; h=[max(i.height for i in r) for r in sat]; S=Image.new("RGB",(w*s+8*(s-1),sum(h)+8*(len(h)-1)),(40,40,40)); y=0
for r,q in zip(sat,h): [S.paste(i,(n*(w+8),y)) for n,i in enumerate(r)]; y+=q+8
S.save(o)
