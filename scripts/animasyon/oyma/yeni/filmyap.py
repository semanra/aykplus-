"""filmyap.py squat|otur CIKTI.mp4 : çizilmiş karelerden ışıklı video"""
import json,subprocess as sp,shutil; from filmkur import *; from maskeler import INI,CIK; from PIL import ImageDraw,ImageFont
t,c=sys.argv[1:3]; d=f"y/film_{t[0]}"; J=json.load(open(d+"/is.json"))["kareler"]; kd=os.environ.get("KADEME","0"); out=os.path.abspath(f"{d}/f"+("" if kd=="0" else "_k"+kd)); os.makedirs(out,exist_ok=True); [os.remove(x) for x in __import__("glob").glob(out+"/f_*.png")]
def kz(a,r,g=1.):
    im,ma=[np.array(Image.open(f"{d}/{p}{a}.png").convert("RGBA")) for p in("","m_")]; ma=ma.astype(float); ma[...,0]=np.clip(ma[...,0]*g,0,255); return isik(im,ma,r)
S=[]; n=len(J)
if t=="squat":
    F=lambda i,g=1.: kz(f"{i:03d}","turkuaz",g); S+=[F(0)]*10+[F(i) for i in range(1,n)]; u=[j["u"] for j in J]; alt=S[-1]
    S+=[alt]*5; son=1.
    yg=lambda a:(lambda q:q*q*(3-2*q))(min(1.,max(0.,a)))
    for i in range(n-3,-1,-2): q=u[i]; S.append(F(i,1+(CIK(q)/INI(q)-1)*yg(q/.35)*yg((1-q)/.2)))   # çıkışta biraz daha güçlü; iki uçta sıçramasız
    S+=[S[-1]]*12
else:
    def F(i): a=kz(f"{i:03d}","mor"); b=kz(f"b_{i:03d}","mor"); return np.hstack([a,b])
    K=[F(i) for i in range(n)]; S=[K[0]]*10+K[1:]+[K[-1]]*12+K[-2::-1]+[K[0]]*8
from concurrent.futures import ThreadPoolExecutor as TP
with TP(6) as h: list(h.map(lambda q: Image.fromarray(q[1]).save(f"{out}/f_{q[0]+1:04d}.png"),enumerate(S)))
c=os.path.abspath(c); r=sp.run(["bash","../blender_kilit.sh","/c/Program Files/Blender Foundation/Blender 5.3/blender.exe","-b","--factory-startup","-P","mp4_b.py","--",out,c,"24"],capture_output=True,text=True); print(len(S),"kare",[l for l in (r.stdout+r.stderr).splitlines() if "Error" in l or "MP4" in l or "rror:" in l][:6])
