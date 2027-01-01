import numpy as np,sys,otur_d as O; from kemikler import *
for f in(-1,-.75,-.5,-.25,0):
    d=O.otur(f); a=aci(d); print(f,*[(s,"ayak",round(a[s]["bilek"][2]-O.ALT("ay"+s,d["ayk"+s]),4),"el",round(a[s]["el_bilek"][2]-O.ALT("el"+s,d["el"+s]),4),a[s]["el_bilek"][:2].tolist(),"dirsek",a[s]["dirsek_ic"],"bilek bük",a[s]["bilek_bukum"],"diz",a[s]["diz_ic"]) for s in "LR"],sep="\n   ")
    print("   topuk",*[(np.array(a[s]["bilek"][:2])+(d["ayk"+s]@O.TB["topuk"+s])[:2]).round(4).tolist() for s in "LR"],"bilek",*[a[s]["bilek"][:2].tolist() for s in "LR"])
