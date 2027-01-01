"""sayfa5.py squat|otur HEDEF : 5 aşama, ışıklı, iki görünüş + uygulama çizimi"""
import sys,pickle; from filmkur import *; from aciciz import FT,BG,eklemler,ac; from PIL import ImageDraw
import os; t,hed=sys.argv[1:3]; AS=os.environ.get("ASAMA","y/asama"); GR=(190,198,193); AK=(232,237,234)
def kirp(im,w,h,cx=.5,cy=.5,o=1.): i=Image.fromarray(im); W,H=i.size; cw=W*o; ch=cw*h/w; x=(W-cw)*cx; y=max(0,(H-ch)*cy); return i.crop((round(x),round(y),round(x+cw),round(y+ch))).resize((w,h),Image.LANCZOS)
def kz(k,a,r,g=1.):
    im,ma=[np.array(Image.open(f"{k}/{p}{a}.png").convert("RGBA")) for p in("","m_")]; ma=ma.astype(float); ma[...,0]=np.clip(ma[...,0]*g,0,255); return isik(im,ma,r,ol=im.shape[1]/600)
if t=="squat":
    U=[("sc1","sy1",1,"1. Ayakta","0.00"),("sc2","sy2",1,"2. Yarım iniş","0.50"),("sc3","sy3",1,"3. En alt","1.00"),("sc4","sy2",.9/.8,"4. Yarım çıkış","0.50"),("sc1","sy1",1,"5. Ayakta","0.00")]; w,h1,h2=560,660,620; r="turkuaz"; bas="Barlı squat, beş aşama"; app="../tur128/app_44.png"; kp=dict(cx=.35,cy=.55,o=.92),dict(cx=.35,cy=.55,o=.80); alt="Alt sırada yakındaki disk, sırt görünsün diye gizlendi."; S="y/s3/s_%s.pkl"
else:
    U=[("oo1","b_oo1",1,"1. Başlangıç","-1.00"),("oo2","b_oo2",1,"2. Dizler kalkıyor","-0.50"),("oo3","b_oo3",1,"3. Dizler yukarıda","0.00"),("oo4","b_oo4",1,"4. Öbür yana iniyor","0.50"),("oo5","b_oo5",1,"5. Öbür yan","1.00")]; w,h1,h2=600,520,520; r="mor"; bas="90/90 kalça geçişi, beş aşama"; app="../tur128/app_190.png"; kp=dict(o=.88,cy=.6),dict(o=.88,cy=.6); alt="Alt sıra arkadan."; S=None
yan=900; o=Image.new("RGB",(w*5+yan,120+h1+h2+50),BG); D=ImageDraw.Draw(o); D.text((28,16),bas,font=FT(42,1),fill=AK); D.text((28,120+h1+h2+8),alt,font=FT(24),fill=GR)
for i,(a,b,g,ad,f) in enumerate(U):
    o.paste(kirp(kz(AS,a,r,1),w,h1,**kp[0]),(i*w,120)); o.paste(kirp(kz(AS,b,r,g),w,h2,**kp[1]),(i*w,120+h1)); D.text((i*w+28,76),ad,font=FT(28,1),fill=AK)
    d=pickle.load(open((S%f) if S else (f"y/o6{'n' if float(f)<=0 else 'p'}/o_{f}.pkl"),"rb")); e=eklemler(d); k=[ac(e[s]["kalca"],e[s]["diz"],e[s]["bilek"]) for s in "LR"]; D.text((i*w+28,120+h1+h2-44),("diz iç açısı %.0f°"%k[0]) if t=="squat" else "dizler %.0f° ve %.0f°"%tuple(k),font=FT(24),fill=GR)
A=Image.open(app).convert("RGB"); A=A.resize((yan-40,int((yan-40)*A.height/A.width)),Image.LANCZOS); o.paste(A,(w*5+20,130)); D.text((w*5+24,76),"Uygulamadaki çizim",font=FT(28,1),fill=AK)
if t=="squat": b=kirp(kz(AS,"sa3",r),yan-40,h1+h2-A.height-40,cx=.5,cy=.62,o=.72); o.paste(b,(w*5+20,150+A.height)); D.text((w*5+36,160+A.height),"En alt, arkadan",font=FT(26),fill=GR)
else: b=kirp(kz(AS,"oy1",r),yan-40,h1+h2-A.height-40,cx=.5,cy=.7,o=.9); o.paste(b,(w*5+20,150+A.height)); D.text((w*5+36,160+A.height),"Başlangıç, yandan",font=FT(26),fill=GR)
o.save(hed); o.resize((o.width//2,o.height//2),Image.LANCZOS).save(f"g/s5_{t}.png"); print(o.size)
