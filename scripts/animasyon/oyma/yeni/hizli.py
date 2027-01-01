"""hizli.py ETIKET mesh.npz [bas=..] [f4=kafes.npz] [bar=çözüm.npz] [tip=ayak|squat|otur|yakin:...] [sut=6] [w=420] : hızlı gri önizleme sayfası g/_ETIKET.png. cozum (Y) verilirse f4 gerekir."""
import sys,json,subprocess as sp,os,numpy as np
et,me=sys.argv[1:3]; o=dict(q.split("=",1) for q in sys.argv[3:]); w=int(o.get("w",420)); K=dict(ayak=[("on",[0,4,5.4,.88]),("yan",[90,4,5.4,.88]),("arka",[180,4,5.4,.88]),("cap",[-35,8,5.4,.88]),("acap",[140,8,5.4,.88])],squat=[("on",[0,5,4.6,.6]),("yan",[90,3,4.6,.6]),("arka",[180,8,4.6,.6]),("cap",[-40,10,4.6,.6]),("acap",[140,10,4.6,.6])],otur=[("on",[0,8,4.3,.36]),("yan",[90,5,4.3,.36]),("arka",[180,10,4.3,.36]),("cap",[-42,14,4.3,.36]),("acap",[140,14,4.3,.36]),("yan2",[-90,5,4.3,.36]),("ust",[0,80,4.3,.2])],
 kalca=[("k1",[180,2,1.6,.5,.1]),("k2",[130,5,1.6,.5,.05]),("k3",[0,2,1.4,.5,-.1]),("k4",[90,3,1.7,.5,0]),("k5",[-40,10,1.6,.55,-.05]),("k6",[20,-25,1.7,.4,0])],omuz=[("o1",[-35,8,1.6,1.0,-.1]),("o2",[90,0,1.6,1.0,-.05]),("o3",[150,12,1.7,1.0,0]),("o4",[0,5,1.7,1.0,-.1]),("o5",[180,10,1.7,1.0,0]),("o6",[35,40,1.6,1.0,0])])
t=o.get("tip","ayak"); z0=float(o.get("z",0)); b={"ayak":(w,int(w*1.75)),"squat":(w,int(w*1.1)),"otur":(w,int(w*.8))}.get(t,(w,int(w*.9))); kam=[(f"{et}_{a}",[q[0],q[1],q[2],q[3]+z0]+q[4:],b) for a,q in K[t]]; J=dict(mesh=me,kam=kam)
if "bas" in o: J["bas"]=o["bas"]
if "f4" in o: J["f4"]=o["f4"]
if "bar" in o: J["bar"]=[float(x) for x in np.load(o["bar"])["bar"]]; J["plaka"]=int(o.get("plaka",1))
json.dump([J],open(f"g/{et}.json","w")); r=sp.run(["bash","../blender_kilit.sh","/c/Program Files/Blender Foundation/Blender 5.3/blender.exe","-b","--factory-startup","-P","hizli_b.py","--",os.path.abspath("g"),f"g/{et}.json"],capture_output=True,text=True); [print(l) for l in (r.stdout+r.stderr).splitlines() if "Error" in l or "Traceback" in l]
sp.run([sys.executable,"sayfa.py",f"g/_{et}.png",o.get("sut","6"),str(w)]+[f"g/{k[0]}.png" for k in kam]); print(f"g/_{et}.png")
