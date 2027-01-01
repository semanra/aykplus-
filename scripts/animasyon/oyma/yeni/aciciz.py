"""aciciz.py : resmin üstüne iskelet açılarını yazar. iz(p,kam,W,H) dünya noktasını piksele çevirir (cok.py kamerası: 85 mm, 36 mm algılayıcı)."""
import numpy as np,math,pickle; from PIL import Image,ImageDraw,ImageFont; from kemikler import *
FT=lambda s,b=0:ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf"%("b" if b else ""),s); BG=(12,14,13)
def iz(p,kam,W,H):
    q=[float(x) for x in kam.split(":")]; A,e=math.radians(q[0]),math.radians(q[1]); T=np.array([q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3]]); d=np.array([math.sin(A)*math.cos(e),-math.cos(A)*math.cos(e),math.sin(e)]); C=T+d*q[2]; r=np.array([math.cos(A),math.sin(A),0]); u=np.cross(d,r); v=np.asarray(p)-C; z=-(v@d); f=85/36*max(W,H); return np.array([W/2+f*(v@r)/z,H/2-f*(v@u)/z])
def eklemler(d):
    T=kur(d); ap=lambda a,p:T[a][0]@p+T[a][1]; return {s:dict(kalca=ap("pelvis",HC[s]),diz=ap("uyluk"+s,KC[s]),bilek=ap("kaval"+s,AN[s]),omuz=ap("kus"+s,SH[s]),dirsek=ap("ust"+s,EL[s]),el=ap("on"+s,WR[s])) for s in "LR"}
def ac(a,b,c): return math.degrees(math.acos(np.clip(un(a-b)@un(c-b),-1,1)))
def zemin(p): i=Image.open(p).convert("RGBA"); b=Image.new("RGB",i.size,BG); b.paste(i,(0,0),i); return b
def kesik(g,a,b,f,w=3,n=14):
    a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); k=int(L/n)
    for i in range(0,k,2): g.line([tuple(a+(b-a)*i/k),tuple(a+(b-a)*min(i+1,k)/k)],fill=f,width=w)
def eklem_ciz(g,P,t,f,bo=30,w=4,yon=(14,-40)):   # P: üç piksel nokta
    g.line([tuple(P[0]),tuple(P[1]),tuple(P[2])],fill=f,width=w,joint="curve"); [g.ellipse([p[0]-7,p[1]-7,p[0]+7,p[1]+7],fill=f) for p in P]; x,y=P[1][0]+yon[0],P[1][1]+yon[1]; b=g.textbbox((x,y),t,font=FT(bo,1)); g.rounded_rectangle([b[0]-8,b[1]-5,b[2]+8,b[3]+7],8,fill=(12,14,13)); g.text((x,y),t,font=FT(bo,1),fill=f)
