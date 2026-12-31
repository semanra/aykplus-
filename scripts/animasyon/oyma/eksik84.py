"""python eksik84.py [sn=560] : hepsi84'ün eksik kalan resimlerini küçük parçalarla çizer; boş bellek 5 GB altındaysa bekler; süre bitince durur (yeniden çağrılınca sürer)"""
import subprocess as sp,sys,os,time; from PIL import Image
T=time.time(); SN=float(sys.argv[1]) if len(sys.argv)>1 else 560; b,n,f="1200x900","1000x800","900x720"; L=":.07:-.76:-.18"; R=":.07:-.03:-.65"
def var(a):
    try: Image.open(f"son84/{a}.png").load(); return True
    except Exception: return False
A=dict(on=("0:3:5.0:.885","900x1500"),yan=("-90:3:5.0:.885","900x1500"),arka=("180:3:5.0:.885","900x1500"),f1arka=("180:4:1.15:.12:.03",f),f3dis=("90:3:1.15:.12:.0",f),f4on=("0:10:1.15:.12:-.05",f),f5alt=("180:-75:1.25:.0:-.03",f),f6capraz=("145:10:1.15:.12:.03",f))
G=dict(cap=("-42:14:4.5:.36:-.12",b),yan=("90:7:4.0:.38:-.10",b),arka=("180:12:4.0:.38:-.05",b))
B=dict(G,a1=("-10:18:1.2"+L,f),a2=("-75:14:1.2"+L,f),a3=("80:25:1.2"+L,f),a4=("-150:16:1.3"+R,f),a5=("20:22:1.3"+R,f),h1=("180:12:1.5:.14:0:-.08",n),h2=("-140:12:1.5:.14:0:-.1",n),h3=("-105:10:1.5:.14:0:-.1",n),h4=("180:12:1.9:.2",n),h5=("140:14:1.9:.2",n),h6=("5:22:1.6:.2",n),h7=("90:8:1.9:.2",n))
O=dict(G,a1=("-90:8:1.3:.07:-.78:-.12",f),a2=("-20:20:1.3:.07:-.78:0",f),a3=("140:14:1.3:.08:-.76:.12",f),k1=("90:6:1.9:.2",n),k2=("75:4:1.0:.14:-.02",n),k3=("0:20:1.7:.2",n),k4=("0:35:1.1:.12:-.1",n),k5=("180:12:1.9:.2",n))
LB={k:B[k] for k in("cap","yan","arka","h4","h5","h6")}
IS=[]
for m in "CG":
    IS+=[("eay"+m,"T0_ayakta.npz","bas_ayak4.npz","w_s",A,m),("ebas"+m,"T0_bas.npz","z_bas_bas.npz","t_bas",B,m),("eorta"+m,"T0_orta.npz","z_orta_bas.npz","t_orta",O,m),("ebit"+m,"T0_bit.npz","z_bit_bas.npz","t_bit",G,m),("lbas"+m,"YL_bas.npz","y/L30_bas.npz","t2_bas",LB,m)]
kalan=0
for h,d,k,y,V,m in IS:
    E=[a for a in V if not var(h+"_"+a)]
    while E:
        if time.time()-T>SN-110: kalan+=len(E); break
        while float(sp.check_output([sys.executable,"bellek.py"]))<5 and time.time()-T<SN-110: print("bellek az, bekliyorum",flush=True); time.sleep(20)
        P,E=E[:4],E[4:]; e=dict(os.environ,ORNEK="16" if m=="C" else "10")
        if "ay" in h: e["ZEM"]="yok"
        sp.run(["bash","gor.sh",d,k,y,"son84"," ".join(f"{h}_{a}={V[a][0]}=arka7={V[a][1]}" for a in P)]+(["1"] if m=="G" else []),env=e)
        bad=[a for a in P if not var(h+"_"+a)]; print(h,P,"ÇİZİLMEDİ "+str(bad) if bad else "tamam",round(time.time()-T),flush=True)
print("KALAN",kalan)
