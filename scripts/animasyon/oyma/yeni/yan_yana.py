"""yan_yana.py : 143'ün kareleri ile EEVEE kareleri yan yana + titreme ölçümü"""
import numpy as np,os,glob; from PIL import Image,ImageDraw; from aciciz import FT; from concurrent.futures import ThreadPoolExecutor as TP
A=sorted(glob.glob("y/film_s2/f_k3/f_*.png")); B=sorted(glob.glob("y/plan/film_e/f_k3/f_*.png")); os.makedirs("y/plan/yan",exist_ok=True); print(len(A),len(B))
def y(i):
    a,b=[Image.open(x).convert("RGB").crop((150,150,990,1260)) for x in(A[i],B[i])]; o=Image.new("RGB",(1700,1170),(12,14,13)); o.paste(a,(0,60)); o.paste(b,(860,60)); D=ImageDraw.Draw(o); D.text((20,10),"Şimdiki çizim (143): film 40 dk",font=FT(34),fill=(230,230,230)); D.text((880,10),"EEVEE: film 8 dk",font=FT(34),fill=(230,230,230)); o.save(f"y/plan/yan/f_{i+1:04d}.png"); return [np.asarray(x,float).mean(2)[300:950,100:740] for x in(a,b)]
with TP(6) as h: R=list(h.map(y,range(len(A))))
for k,n in enumerate(("Cycles","EEVEE")): X=[r[k] for r in R]; print(n,"titreme",round(np.mean([np.abs(X[i-1]-2*X[i]+X[i+1]).mean() for i in range(12,60)]),2),"hareket",round(np.mean([np.abs(X[i]-X[i-1]).mean() for i in range(12,60)]),2))
Image.fromarray(np.vstack([np.array(Image.open(f"y/plan/yan/f_{i:04d}.png")) for i in(5,38)])).save("g/yan.png")
