"""teslim.py NO [kusurlu] : bitmiş film karelerini iki zeminde birleştirir, "30 hareket/koyu|acik" klasörüne koyar; 5 karelik denetim sayfası g/son_NO.png"""
import sys,os,json,glob,importlib,subprocess as sp; sys.path[:0]=["h"]; no_=sys.argv[1]; H=importlib.import_module("h"+no_); ku="kusurlu/" if len(sys.argv)>2 else ""; T="../../AYK+ Hareket videoları (deneme)/30 hareket/"; d=f"y/h/{no_}/f"; renk=getattr(H,"RENK","turkuaz"); C=[]
for t in("koyu","acik"): os.makedirs(T+ku+t,exist_ok=True); C.append(f"{T}{ku}{t}/{H.AD}.mp4")
import time,atexit; K="y/teslim_kilit"      # aynı anda tek birleştirme: bellek yetmiyor
while True:
    try: os.mkdir(K); break
    except FileExistsError:
        if time.time()-os.path.getmtime(K)>2400: os.rmdir(K)
        time.sleep(5)
atexit.register(lambda:os.rmdir(K))
print(sp.run([sys.executable,"film2t.py",d,*C,renk],capture_output=True,text=True).stdout)
from PIL import Image
for t in("koyu","acik"):
    L=sorted(glob.glob(f"{d}/v_{t}/f_*.png")); n=len(L); I=[Image.open(L[int(a*(n-1))]).convert("RGB") for a in(.03,.17,.32,.5,.62,.8)]; w,h=I[0].size; w2,h2=640,round(h*640/w); S=Image.new("RGB",(3*w2,2*h2)); [S.paste(i.resize((w2,h2),3),((k%3)*w2,(k//3)*h2)) for k,i in enumerate(I)]; S.save(f"g/son_{no_}_{t}.png")
for c in C: print(c.split("/")[-2:],round(os.path.getsize(c)/1e6,2),"MB")
