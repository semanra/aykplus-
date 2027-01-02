import sys; sys.path[:0]=["h"]; import importlib,numpy as np; from poz import *
for n in sys.argv[1].split(","):
    H=importlib.import_module(f"h{n}"); print("==",n)
    for u in [float(x) for x in (sys.argv[2] if len(sys.argv)>2 else "0,.5,1").split(",")]:
        try: d,A=H.poz(u); a=aci(d); q,r=a["L"],a["R"]; print(u,"diz",round(180-q["diz_ic"]),round(180-r["diz_ic"]),"kalça",q["kalca"].round(2),"dizY",q["diz"].round(2),"bilek",q["bilek"].round(2),"omuz",q["omuz"].round(2),"dirsek",round(180-q["dirsek_ic"]),q["dirsek"].round(2),"el",q["el_bilek"].round(2),round(float(d.get("bilek_L",-1)),0),d.get("_bilgi",""))
        except Exception as x: print(u,"HATA",repr(x)[:200])
