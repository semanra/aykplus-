"""python ciz93.py SN is1 [is2...] : eksik resimleri küçük parçalarla son93'e çizer. iş = harf+poz+tür, ör. yayG, lbasC, zortaG. y/l = önceki (ayakta+dizler / indirilmiş başlangıç), z = yeni"""
import subprocess as sp,sys,os,time; from PIL import Image
T=time.time(); SN=float(sys.argv[1]); b,n,f="1200x900","1000x800","900x720"; L=":.07:-.76:-.18"; R=":.07:-.03:-.65"
def var(a):
    try: Image.open(f"son93/{a}.png").load(); return True
    except Exception: return False
A=dict(on=("0:3:5.0:.885","900x1500"),yan=("-90:3:5.0:.885","900x1500"),arka=("180:3:5.0:.885","900x1500"),f1arka=("180:4:1.15:.12:.03",f),f3dis=("90:3:1.15:.12:.0",f),f4on=("0:10:1.15:.12:-.05",f),f5alt=("180:-75:1.25:.0:-.03",f),f6capraz=("145:10:1.15:.12:.03",f),k1on=("0:3:1.2:.88","900x800"),k2alt=("0:-15:1.2:.86","900x800"),k3arka=("180:3:1.2:.88","900x800"),b1arka=("180:4:1.5:1.13","900x800"),b2cap=("145:4:1.5:1.13","900x800"),b4oncap=("60:4:1.5:1.13","900x800"))
G=dict(cap=("-42:14:4.5:.36:-.12",b),yan=("90:7:4.0:.38:-.10",b),arka=("180:12:4.0:.38:-.05",b))
B=dict(G,a1=("-10:18:1.2"+L,f),a2=("-75:14:1.2"+L,f),a4=("-150:16:1.3"+R,f),h1=("180:12:1.5:.14:0:-.08",n),h2=("-140:12:1.5:.14:0:-.1",n),h3=("-105:10:1.5:.14:0:-.1",n),h5=("140:14:1.9:.2",n),h6=("5:22:1.6:.2",n),h7=("90:8:1.9:.2",n),h8=("180:2:1.3:.10:0:-.05",n))
O=dict(G,a1=("-90:8:1.3:.07:-.78:-.12",f),a3=("140:14:1.3:.08:-.76:.12",f),k1=("90:6:1.9:.2",n),k3=("0:20:1.7:.2",n),k4=("0:35:1.1:.12:-.1",n),k5=("180:12:1.9:.2",n),k6=("0:35:.75:.115:-.14",n))
YZ=os.environ.get("YZ","4")
P=dict(yay=("P0_ayakta","bas_ayak4","w2_s",A),yorta=("P0_orta","z_orta_bas","t2_orta",O),lbas=("P0_bas","L30_bas","t2_bas",B),lbit=("P0_bit","L30_bit","t2_bit",G),zay=("N_ayakta","bas_ayak4",f"w{YZ}_s",A),zorta=("N_orta","z_orta_bas",f"t{YZ}_orta",O),zbas=("N_bas","L30_bas",f"t{YZ}_bas",B),zbit=("N_bit","L30_bit",f"t{YZ}_bit",G))
kalan=0
for t in sys.argv[2:]:
    h,m=t[:-1],t[-1]; d,k,y,V=P[h]; E=[a for a in V if not var(f"{t}_{a}")]
    while E:
        if time.time()-T>SN-100: kalan+=len(E); break
        while float(sp.check_output([sys.executable,"bellek.py"]))<5 and time.time()-T<SN-100: print("bellek az, bekliyorum",flush=True); time.sleep(20)
        S,E=E[:4],E[4:]; e=dict(os.environ,ORNEK="16" if m=="C" else "10")
        if "ay" in h: e["ZEM"]="yok"
        sp.run(["bash","gor.sh",d+".npz",k+".npz",y,"son93"," ".join(f"{t}_{a}={V[a][0]}=arka7={V[a][1]}" for a in S)]+(["1"] if m=="G" else []),env=e); bad=[a for a in S if not var(f"{t}_{a}")]; print(t,S,"ÇİZİLMEDİ "+str(bad) if bad else "tamam",round(time.time()-T),flush=True)
print("KALAN",kalan)
