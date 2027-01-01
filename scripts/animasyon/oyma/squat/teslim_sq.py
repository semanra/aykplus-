import sys,os; sys.argv=[sys.argv[0],sys.argv[1]]; from PIL import Image,ImageDraw,ImageFont; H=sys.argv[1]; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s)
V=[("o1","Ön omuz: çizgiler burada dalgalı, çizim düzeltmesi ister"),("o2","Koltuk altı: düzeldi, kanat kası yumuşak"),("k2","Kalça kıvrımı: üst ucunda küçük yarık kaldı"),("k3","Kasık: kapalı ve temiz"),("a1","Bilek: topuk yerde, bilek önü hafif köşeli")]
o=Image.new("RGB",(1810,len(V)*810-10),(60,60,60))
for r,(k,t) in enumerate(V):
    for c,h in enumerate("GC"):
        s=Image.open(f"k/{h}_{k}.png").convert("RGBA"); b=Image.new("RGB",s.size,(12,14,13)); b.paste(s,(0,0),s); ImageDraw.Draw(b).text((18,10),t if c==0 else "Çizgili",font=F(28),fill=(225,230,226)); o.paste(b,(c*910,r*810))
o.save(os.path.join(H,"126 squat, zor yerler yakından.png"))
