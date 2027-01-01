"""once_sonra.py HEDEF : şekil düzeltmelerinin yakından önce/sonrası (ışıklı) : kalça yan ve arka, diz üstü, kasık altı, 90/90 ayak izi"""
import sys; from filmkur import *; from aciciz import FT,BG; from PIL import ImageDraw
AK=(232,237,234); GR=(190,198,193)
def al(d,a,b,r="turkuaz",m2=None):
    im,ma=[np.array(Image.open(f"{d}/{p}{a}.png").convert("RGBA")) for p in("","m_")]
    if m2: ma=np.array(Image.open(m2).convert("RGBA"))
    return Image.fromarray(isik(im,ma,r,ol=im.shape[1]/600*1.3)).crop(b)
S=[("Kalça, yandan (en alt)","y/yk0","y/yk6","b_alt",(330,250,830,650)),("Kalça, arkadan (en alt)","y/yk0","y/yk6","alt",(30,230,630,710)),("Diz üstü (en alt)","y/yk0","y/yk6","alt2",(150,250,650,650)),("Kasığın altı (ayakta)","y/yk0","y/yk1","ayakta",(100,250,700,730))]
w,h=900,720; o=Image.new("RGB",(4*w+60,110+2*(h+64)),BG); D=ImageDraw.Draw(o); D.text((28,16),"Şekil düzeltmeleri, yakından",font=FT(42,1),fill=AK)
for i,(t,e,y_,a,b) in enumerate(S):
    x=(i%2)*(2*w+40); y=158+(i//2)*(h+64); D.text((x+20,y-46),t+": önce",font=FT(28,1),fill=AK); D.text((x+w+30,y-46),"şimdi",font=FT(28,1),fill=AK)
    for k,d in enumerate((e,y_)): o.paste(al(d,a,b).resize((w,h),Image.LANCZOS),(x+k*(w+10),y))
o.save(sys.argv[1]); o.resize((o.width//2,o.height//2),Image.LANCZOS).save("g/once_sonra.png"); print(o.size)
