"""filmyap.py squat|otur CIKTI.mp4 : çizilmiş karelerden ışıklı video. KLASOR=y/film_s: 600 piksellik eski kareler (varsayılan büyük boy: y/film_s2, y/film_o2)"""
import json,subprocess as sp,shutil; from concurrent.futures import ThreadPoolExecutor as TP; from filmkur import *; from maskeler import INI,CIK; from PIL import ImageDraw,ImageFont
t,c=sys.argv[1:3]; d=os.environ.get("KLASOR") or f"y/film_{t[0]}2"; J=json.load(open(d+"/is.json"))["kareler"]; kd=os.environ.get("KADEME","3"); out=os.path.abspath(f"{d}/f"+("" if kd=="0" else "_k"+kd)); os.makedirs(out,exist_ok=True); [os.remove(x) for x in __import__("glob").glob(out+"/f_*.png")]
def kz(a,r,g=1.):
    im,ma=[np.array(Image.open(f"{d}/{p}{a}.png").convert("RGBA")) for p in("","m_")]; ma=ma.astype(float); ma[...,0]=np.clip(ma[...,0]*g,0,255); return isik(im,ma,r,ol=im.shape[1]/600)
S=[]; n=len(J)
if t=="squat":
    F=lambda i,g=1.: kz(f"{i:03d}","turkuaz",g); Q=list(TP(5).map(F,range(n))); S+=[Q[0]]*10+Q[1:]; u=[j["u"] for j in J]; alt=S[-1]
    S+=[alt]*5; son=1.
    yg=lambda a:(lambda q:q*q*(3-2*q))(min(1.,max(0.,a)))
    for i in range(n-3,-1,-2): q=u[i]; S.append(F(i,1+(CIK(q)/INI(q)-1)*yg(q/.35)*yg((1-q)/.2)))   # çıkışta biraz daha güçlü; iki uçta sıçramasız
    S+=[S[-1]]*12
else:
    def F(i): a=kz(f"{i:03d}","mor"); b=kz(f"b_{i:03d}","mor"); return np.hstack([a,b])
    with TP(5) as h: K=list(h.map(F,range(n)))
    S=[K[0]]*10+K[1:]+[K[-1]]*12+K[-2::-1]+[K[0]]*8
with TP(4) as h: list(h.map(lambda q: Image.fromarray(q[1]).save(f"{out}/f_{q[0]+1:04d}.png"),enumerate(S)))
c=os.path.abspath(c); r=sp.run(["bash","../blender_kilit.sh","/c/Program Files/Blender Foundation/Blender 5.3/blender.exe","-b","--factory-startup","-P","mp4_b.py","--",out,c,"24"],capture_output=True,text=True); print(len(S),"kare",[l for l in (r.stdout+r.stderr).splitlines() if "Error" in l or "MP4" in l or "rror:" in l][:6])
