"""film2t.py KLASOR KOYU.mp4 ACIK.mp4 [renk] : film_e kareleri -> iki zeminli video (figür bir kez çizilmiş). Sıra is.json 'sira' alanından: [[kare adı, ışık çarpanı, tekrar], ..]; yoksa squat düzeni."""
import sys,json,os,glob,subprocess as sp,numpy as np; from concurrent.futures import ThreadPoolExecutor as TP; import zemin as ZM; from PIL import Image
d,kc,ac=sys.argv[1:4]; renk=sys.argv[4] if len(sys.argv)>4 else "turkuaz"; J=json.load(open(d+"/is.json")); K=J["kareler"]; n=len(K); yg=lambda a:(lambda q:q*q*(3-2*q))(min(1.,max(0.,a)))
S=J.get("sira")
if not S:
    from maskeler import INI,CIK; u=[k["u"] for k in K]; S=[[K[0]["ad"],1,10]]+[[k["ad"],1,1] for k in K[1:-1]]+[[K[-1]["ad"],1,6]]; S+=[[K[i]["ad"],1+(CIK(u[i])/INI(u[i])-1)*yg(u[i]/.35)*yg((1-u[i])/.2),1] for i in range(n-3,-1,-2)]; S[-1][2]=13
for t in("koyu","acik"): os.makedirs(f"{d}/v_{t}",exist_ok=True); [os.remove(x) for x in glob.glob(f"{d}/v_{t}/f_*.png")]
bas=np.cumsum([0]+[s[2] for s in S]); ta=None
import shutil
IS={}      # aynı kare ve ışık bir kez hesaplanır, yinelenenler kopyalanır
for i,(ad,g,tek) in enumerate(S): IS.setdefault((ad,round(float(g),4)),[]).extend(range(bas[i]+1,bas[i]+tek+1))
IS=list(IS.items())
def yap(i):
    (ad,g),Y_=IS[i]; C,A,e=ZM.isikli(d,ad,renk,g,J.get("gen",1453)); h,w=A.shape; go=ZM.golge(f"{d}/g_{ad}.npz",w,h)
    for t in("koyu","acik"):
        im=Image.fromarray(ZM.koy(C,A,e,go,t,renk)); ilk=f"{d}/v_{t}/f_{Y_[0]:04d}.png"; im.save(ilk,compress_level=1); [shutil.copyfile(ilk,f"{d}/v_{t}/f_{y:04d}.png") for y in Y_[1:]]
import cv2; cv2.setNumThreads(2)
with TP(5) as h: list(h.map(yap,range(len(IS))))
for t,c in(("koyu",kc),("acik",ac)):
    r=sp.run(["bash","../blender_kilit.sh","/c/Program Files/Blender Foundation/Blender 5.3/blender.exe","-b","--factory-startup","-P","mp4_b.py","--",os.path.abspath(f"{d}/v_{t}"),os.path.abspath(c),str(J.get("fps",24))],capture_output=True,text=True); print(t,bas[-1],"kare",[l for l in (r.stdout+r.stderr).splitlines() if "rror" in l or "MP4" in l][:4])
