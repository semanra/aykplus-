"""python izgara.py bizim.png x0 y0 x1 y1 cikti.png : aynı kesiti (1280'lik piksel) ızgarayla yan yana"""
import sys; from PIL import Image,ImageDraw,ImageEnhance
f=sys.argv[1]; k=[int(q) for q in sys.argv[2:6]]; o=1100/(k[2]-k[0]); H=int((k[3]-k[1])*o); w=Image.new("RGB",(2210,H))
i=Image.open(f).convert("RGBA"); b=Image.new("RGB",i.size,(0,0,0)); b.paste(i,(0,0),i)
for n,a in enumerate((Image.open("v6_0.png").convert("RGB"),b)):
    s=a.width/1280; c=ImageEnhance.Brightness(a.crop(tuple(int(q*s) for q in k)).resize((1100,H),Image.LANCZOS)).enhance(1.25); d=ImageDraw.Draw(c)
    for x in range((k[0]//20+1)*20,k[2],20): d.line([((x-k[0])*o,0),((x-k[0])*o,H)],fill=(0,130,130) if x%100 else (220,180,0)); d.text(((x-k[0])*o+2,1),str(x),fill=(255,255,0))
    for y in range((k[1]//20+1)*20,k[3],20): d.line([(0,(y-k[1])*o),(1100,(y-k[1])*o)],fill=(0,130,130) if y%100 else (220,180,0)); d.text((2,(y-k[1])*o+1),str(y),fill=(255,255,0))
    w.paste(c,(n*1110,0))
w.save(sys.argv[6])
