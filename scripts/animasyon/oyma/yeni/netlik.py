"""netlik.py HEDEF : 140 (600x680) ile yeni video (1200x1360) aynı boyda: üç an, bütün figür + uyluk yakını. Küçük olan telefondaki gibi büyütülür."""
import sys; from filmkur import *; from aciciz import FT,BG; from PIL import ImageDraw
AK=(232,237,234); GR=(190,198,193)
def al(d,i): im,ma=[np.array(Image.open(f"{d}/{p}{i:03d}.png").convert("RGBA")) for p in("","m_")]; return Image.fromarray(isik(im,ma,"turkuaz",ol=im.shape[1]/600)).resize((1200,1360),Image.BICUBIC)
K=((30,(330,560,930,1160),"Orta iniş"),(54,(300,620,900,1220),"En alt")); g=680; o=Image.new("RGB",(4*g+30,110+2*(g+60)),BG); D=ImageDraw.Draw(o); D.text((28,16),"Netlik: aynı kare, aynı boy",font=FT(42,1),fill=AK)
for s,(i,b,ad) in enumerate(K):
    y=150+s*(g+60); D.text((28,y-44),ad,font=FT(28,1),fill=AK)
    for k,(d,t) in enumerate((("y/film_s","Eski (140), 600 x 680"),("y/film_s2","Yeni, 1200 x 1360"))):
        im=al(d,i); x=k*(2*g+30); D.text((x+300,y-42),t,font=FT(26),fill=GR); t_=im.resize((600,680),Image.LANCZOS) if 0 else im.crop((60,0,1140,1360)).resize((g*1080//1360,g),Image.LANCZOS); o.paste(t_,(x+(g-t_.width)//2,y)); o.paste(im.crop(b).resize((g,g),Image.LANCZOS),(x+g,y))
o.save(sys.argv[1]); o.resize((o.width//2,o.height//2),Image.LANCZOS).save("g/netlik.png"); print(o.size)
