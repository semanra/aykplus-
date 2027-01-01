"""teslim129.py cozum.pkl cozum.npz HEDEF : squat yandan (yakın disk gizli) + açı çizgileri, yan kalça yakın"""
import sys; from aciciz import *
d=pickle.load(open(sys.argv[1],"rb")); b=np.load(sys.argv[2])["bar"]; K="90:3:4.0:.62:-.03"; W,H=1100,1200; e=eklemler(d)["L"]; z=lambda p:iz(p,K,W,H)
i=zemin("r/129yan.png"); ham=i.copy(); g=ImageDraw.Draw(i); TU,SA,GR=(64,224,208),(255,196,90),(190,198,193)
kn=ac(e["kalca"],e["diz"],e["bilek"]); eklem_ciz(g,[z(e["kalca"]),z(e["diz"]),z(e["bilek"])],"diz iç açısı %.0f°"%kn,TU,yon=(-330,-20))
T=kur(d); kg=T["gogus"][0]@(np.array([0,.03,1.45+dz]))+T["gogus"][1]; kp=T['pelvis'][0]@np.array([0,.03,1.0+dz])+T['pelvis'][1]   # omurga çizgisi: sakrum -> göğüs üstü
lean=math.degrees(math.atan2(-(kg-kp)[1],(kg-kp)[2])); sh=e["diz"]-e["bilek"]; shin=math.degrees(math.atan2(-sh[1],sh[2])); a,c=z(kp),z(kg); g.line([tuple(a),tuple(c)],fill=SA,width=4); kesik(g,a,(a[0],c[1]),SA,2); g.text((a[0]+14,(a[1]+c[1])/2-60),"gövde eğimi %.0f°"%lean,font=FT(28,1),fill=SA)
q=z(e["bilek"]); kesik(g,q,(q[0],z(e["diz"])[1]),TU,2); g.text((q[0]+16,q[1]-120),"kaval %.0f°"%shin,font=FT(28,1),fill=TU)
bx=z([0,b[1],b[2]]); ayk=z([e["bilek"][0],b[1],0]); kesik(g,bx,ayk,(240,240,240),2); g.text((ayk[0]-120,ayk[1]+34),"bar, ayak ortasının üstünde",font=FT(26),fill=GR)
o=Image.new("RGB",(W*2+700,H+96),BG); o.paste(ham,(0,96)); o.paste(i,(W,96)); D=ImageDraw.Draw(o); D.rectangle([0,H+92,2*W,H+96],fill=BG)
for k,(n,t) in enumerate((("129y","Yan kalça, yandan"),("129k","Yan kalça, arkadan çapraz"))): q=zemin(f"r/{n}.png"); q=q.resize((700,int(700*q.height/q.width)),Image.LANCZOS); o.paste(q,(2*W,60+k*630)); D.text((2*W+16,20+k*630),t,font=FT(26),fill=GR)
D.text((28,22),"Squat, en alt nokta, yandan",font=FT(40,1),fill=(230,235,232)); D.text((W+28,28),"Aynı resim, açılarla",font=FT(32),fill=GR); D.text((28,112),"Yakındaki disk, sırt görünsün diye gizlendi.",font=FT(24),fill=GR)
o.save(sys.argv[3]); o.resize((o.width//2,o.height//2)).save("g/t129.png"); print(kn,lean,shin)
