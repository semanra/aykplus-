"""teslim131.py cozum.pkl HEDEF : 90/90 başlangıç, üstten iki diz açısı + önden + yandan"""
import sys; from aciciz import *
d=pickle.load(open(sys.argv[1],"rb")); K="0:84:4.3:.15:-.10"; W=H=1100; e=eklemler(d); z=lambda p:iz(p,K,W,H); i=zemin("r/131ust.png"); g=ImageDraw.Draw(i); A={}
for s,f,yon,ad in(("L",(180,130,255),(-130,-95),"ön"),("R",(255,196,90),(-130,40),"arka")):
    q=e[s]; A[s]=ac(q["kalca"],q["diz"],q["bilek"]); eklem_ciz(g,[z(q["kalca"]),z(q["diz"]),z(q["bilek"])],"%s diz %.0f°"%(ad,A[s]),f,bo=34,yon=yon)
o=Image.new("RGB",(W+720,H+80),BG); D=ImageDraw.Draw(o); o.paste(i,(0,80)); D.text((28,18),"90/90 başlangıç, üstten",font=FT(40,1),fill=(230,235,232))
for k,(n,t) in enumerate((("131on","Önden"),("131yan","Yandan"))): q=zemin(f"r/{n}.png"); q=q.crop((60,90,1060,870) if k==0 else (20,90,1020,870)).resize((700,546),Image.LANCZOS); o.paste(q,(W+10,60+k*590)); D.text((W+24,18+k*590),t,font=FT(28),fill=(190,198,193))
D.rectangle([0,H+76,o.width,H+80],fill=BG); o.save(sys.argv[2]); o.resize((o.width*2//3,o.height*2//3)).save("g/t131.png"); print(A)
