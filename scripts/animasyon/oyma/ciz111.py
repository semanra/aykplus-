"""python ciz111.py SN is... : 111 turu resimleri, son111/. iş = harf+poz+tür (ybasG, zortaC). y = önceki (kol uzamış), z = yeni. Bütün figürün öncekileri son101'den alınır"""
import subprocess as sp,sys,os,time,shutil; from PIL import Image
T=time.time(); SN=float(sys.argv[1]); os.makedirs("son111",exist_ok=True); b="1200x900"; d="900x800"
def var(a):
    try: Image.open(f"son111/{a}.png").load(); return True
    except Exception: return False
G=dict(cap=("-42:14:4.5:.36:-.12",b),yan=("90:7:4.0:.38:-.10",b),arka=("180:12:4.0:.38:-.05",b))
O=dict(o1=("0:6:1.9:.42:-.02",d),o2=("90:4:1.7:.42:.02",d),o3=("180:8:1.9:.42:-.02",d),o4=("140:10:1.7:.42:.02:.10",d))
P=dict(ybas=("P0_bas","L30_bas","t5_bas",O),yorta=("P0_orta","z_orta_bas","t5_orta",O),zbas=("N_bas","B_bas","t5_bas",{**G,**O}),zorta=("N_orta","B_orta","t5_orta",{**G,**O}),zbit=("N_bit","B_bit","t5_bit",G))
kalan=0
for t in sys.argv[2:]:
    h,m=t[:-1],t[-1]; du,k,y,V=P[h]; E=[a for a in V if not var(f"{t}_{a}")]
    while E:
        if time.time()-T>SN-100: kalan+=len(E); break
        S,E=E[:4],E[4:]; e=dict(os.environ,ORNEK="16" if m=="C" else "10")
        sp.run(["bash","gor.sh",du+".npz",k+".npz",y,"son111"," ".join(f"{t}_{a}={V[a][0]}=arka7={V[a][1]}" for a in S)]+(["1"] if m=="G" else []),env=e); print(t,S,[a for a in S if not var(f"{t}_{a}")] or "tamam",round(time.time()-T),flush=True)
print("KALAN",kalan)
