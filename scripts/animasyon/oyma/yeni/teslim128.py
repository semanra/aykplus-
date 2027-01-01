"""teslim128.py HEDEF : oran, önceki ve yeni, ayakta ön-yan-arka; diz ve kalça hizası, insan oranıyla tablo"""
import sys; from PIL import Image,ImageDraw,ImageFont; from olcu import E,Y,R
F=lambda s,b=0:ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf"%("b" if b else ""),s); BG=(12,14,13); W,Hh=560,1032; o=Image.new("RGB",(W*6+60,Hh+560),BG); d=ImageDraw.Draw(o)
for a,(h,t) in enumerate((("E","Önceki"),("A","Yeni"))):
    for c,(v,vt) in enumerate((("on","önden"),("yan","yandan"),("arka","arkadan"))):
        i=Image.open(f"son/128{h}_{v}.png").convert("RGBA"); k=W/i.width; i=i.resize((W,int(i.height*k)),Image.LANCZOS); x=a*(3*W+60)+c*W; o.paste(i,(x,40),i); d.text((x+18,14),f"{t}, {vt}",font=F(32),fill=(225,230,226))
        H,r=(E,Y)[a]; 
d.line([(3*W+30,20),(3*W+30,Hh)],fill=(70,75,72),width=3); y=Hh+70; X=[120,760,1100,1440]
[d.text((x,y),t,font=F(34,1),fill=(225,230,226)) for x,t in zip(X,("Boya göre yüzde","Önceki","Yeni","İnsan (Drillis-Contini)"))]
for i,(k,ad) in enumerate((("diz","Diz yüksekliği"),("kalça","Kalça yüksekliği"),("uyluk","Uyluk boyu"),("kaval","Kaval boyu"),("üst kol","Üst kol"),("ön kol","Ön kol"),("omuz-bilek","Omuzdan bileğe"))): [d.text((x,y+52+i*50),t,font=F(34),fill=c) for x,t,c in zip(X,(ad,f"%{100*E[1][k]/E[0]:.1f}".replace(".",","),f"%{100*Y[1][k]/Y[0]:.1f}".replace(".",","),f"%{R[k]:.1f}".replace(".",",")),((200,205,201),(235,150,110),(120,220,190),(200,205,201)))]
d.text((2160,y),"Ne değişti",font=F(34,1),fill=(225,230,226)); [d.text((2160,y+52+i*50),t,font=F(34),fill=(200,205,201)) for i,t in enumerate(("Kaval 11 cm kısaldı, baldır yeniden biçimlendi.","Üst kol 6, ön kol 1,5 cm uzadı.","Ayak %11, el %5 küçüldü.",f"Boy, başla birlikte {100*E[0]:.0f} cm'den {100*Y[0]:.0f} cm'ye indi.".replace(".",",",0)))]
o.save(sys.argv[1]+"/128 vücut oranı, önceki ve yeni.png"); o.resize((o.width//2,o.height//2)).save("g/t128.png")
