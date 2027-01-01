"""el_bak.py mesh.npz bar.npz CIKTI : iki eli bar üstünde dört yönden hızlı çizer"""
import json,subprocess as sp,os,sys,numpy as np
m,bn,cik=sys.argv[1:4]; b=np.load(bn)["bar"]; k=[]
for s,x in(("L",.405),("R",-.405)):
    for a,(A,e) in dict(on=(0,5),cap=(-40,8),alt=(0,-50),arka=(180,10)).items(): k.append((f"el_{s}_{a}",[A,e,.95,float(b[2])-.02,float(b[1]),x],(420,420)))
json.dump([dict(mesh=m,bar=b.tolist(),plaka=0,kam=k)],open("g/el2.json","w")); r=sp.run(["bash","../blender_kilit.sh","/c/Program Files/Blender Foundation/Blender 5.3/blender.exe","-b","--factory-startup","-P","hizli_b.py","--",os.path.abspath("g"),"g/el2.json"],capture_output=True,text=True); [print(l) for l in (r.stdout+r.stderr).splitlines() if "Error" in l]
sp.run([sys.executable,"sayfa.py",cik,"4","420"]+[f"g/{a}.png" for a,_,_ in k])
