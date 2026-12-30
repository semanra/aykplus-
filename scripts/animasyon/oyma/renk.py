# python renk.py cizim.png : baş / göğüs kemiği / göğüs / karın / uyluk / pazı ortalama rengi (6 ve bizim)
import sys,numpy as np; from PIL import Image
s=Image.open(sys.argv[1]).convert("RGBA"); b=Image.new("RGB",s.size,(12,14,13)); b.paste(s,(0,0),s); b=np.array(b.resize((1280,720),Image.BOX)).astype(float); a=np.array(Image.open("v6_0.png").convert("RGB")).astype(float)
for ad,(x0,y0,x1,y1) in dict(bas=(615,70,680,130),kemik=(641,245,653,262),gogus=(590,265,630,300),karin=(612,392,636,412),altkarin=(615,440,640,480),uyluk=(495,520,545,570),pazi=(505,320,530,370),baldir=(640,625,740,635)).items(): print(ad.ljust(9),a[y0:y1,x0:x1].mean((0,1)).round(),b[y0:y1,x0:x1].mean((0,1)).round())
