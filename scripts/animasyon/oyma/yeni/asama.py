"""asama.py squat|otur : aşama karelerinin iş dosyaları (film_b.py) -> y/asama/is_<ad>.json"""
import json,sys; B=[-.05252886,.92372704]
def yaz(ad,kam,bo,K,ilk,bas,bar=None): json.dump(dict(ilk=ilk,bas=bas,kam=kam,bo=bo,cik="y/asama",bar=bar,kareler=[dict(npz=n,maske=m,ad=ad+a) for n,m,a in K]),open(f"y/asama/is_{ad}.json","w"))
if sys.argv[1]=="squat":
    K=[("y/fs/s_0.00.npz","m/s_i0.000.npy","1"),("y/fs/s_0.50.npz","m/s_i0.500.npy","2"),("y/fs/s_1.00.npz","m/s_i1.000.npy","3"),("y/fs/s_0.50.npz","m/s_c0.500.npy","4")]
    for ad,k in(("sc",[-40,8,6.0,.86]),("sy",[90,4,6.0,.86,-.04]),("sa",[140,8,6.0,.86])): yaz(ad,k,[900,1080],K if ad!="sa" else K[2:3],"y/fs/s_1.00.npz","y/fs/s_1.00_bas.npz",B)
else:
    K=[(f"y/f7{'n' if f<=0 else 'p'}/o_{t}.npz",f"m/o_{f:.3f}.npy",a) for f,t,a in((-1,"-1.00","1"),(-.5,"-0.50","2"),(0,"0.00","3"),(.5,"0.50","4"),(1,"1.00","5"))]
    for ad,k in(("oo",[0,14,4.3,.38]),("oy",[90,8,4.3,.38,-.05]),("oa",[180,16,4.3,.38])): yaz(ad,k,[900,760],K,"y/f7n/o_-1.00.npz","y/f7n/o_-1.00_bas.npz")
