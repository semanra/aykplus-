"""python ciz101.py SN is1 [is2...] : eksik resimleri küçük parçalarla son101'e çizer. iş = harf+poz+tür, ör. yayG, lbasC, zortaG. y = önceki (93 turu), z = yeni"""
import subprocess as sp,sys,os,time; from PIL import Image
T=time.time(); SN=float(sys.argv[1]); b,n,f="1200x900","1000x800","900x720"; L=":.07:-.76:-.18"; R=":.07:-.03:-.65"
def var(a):
    try: Image.open(f"son101/{a}.png").load(); return True
    except Exception: return False
d_="700x700"; e_="700x600"
A=dict(on=("0:3:5.0:.885","900x1500"),yan=("-90:3:5.0:.885","900x1500"),arka=("180:3:5.0:.885","900x1500"),u1=("0:3:.8:.86",d_),u2=("0:-14:.8:.84",d_),u3=("180:3:.8:.86",d_),u4=("150:3:.9:.86",d_),d1=("0:3:.95:.62",d_),d2=("35:4:.8:.62:0:.12",d_),d3=("90:3:.8:.62:0:.12",d_),b1=("180:3:1.6:.38",d_),b2=("180:3:.8:.36:0:.12",d_),b3=("140:3:.9:.36:0:.12",d_),b4=("-150:3:.9:.36:0:.12",d_))
G=dict(cap=("-42:14:4.5:.36:-.12",b),yan=("90:7:4.0:.38:-.10",b),arka=("180:12:4.0:.38:-.05",b))
def el(h,x,y): o=90 if x>0 else -90; T=f".06:{y}:{x}"; return {h+"1":("180:14:.62:"+T,e_),h+"2":(f"{o}:9:.62:"+T,e_),h+"3":("180:70:.7:"+T,e_)}
EL=dict(yorta=[(.55,.23),(-.55,.23)],ybas=[(.55,.15),(-.49,.2)],ybit=[(.49,.2),(-.55,.15)],zorta=[(.45,.2),(-.45,.2)],zbas=[(.40,.15),(-.33,.08)],zbit=[(.33,.08),(-.40,.15)])
def B(h): r=dict(G); [r.update(el(k,*q)) for k,q in zip("LR",EL[h])]; return r
BB=lambda h:dict(B(h),d7=("-20:25:1.2:.12:-.5:-.25",d_),d8=("30:25:1.2:.12:-.4:.42",d_)); OO=lambda h:dict(B(h),d5=("0:20:1.3:.36:-.45:.0",d_),d6=("60:15:1.0:.40:-.42:.12",d_))
def yanac(d,h,k,az): d[k]=(d[k][0].replace(("90:" if k[0]=="L" else "-90:"),az+":",1),d[k][1]); return d  # bacak kapatmasın
_BB,_B=BB,B
BB=lambda h:yanac(_BB(h),h,"R2","-128") if h[0]=="z" else _BB(h)
BT=lambda h:yanac(_B(h),h,"L2","128") if h[0]=="z" else _B(h)
P=dict(yay=("P0_ayakta","bas_ayak4","w4_s",A),yorta=("P0_orta","z_orta_bas","t4_orta",OO("yorta")),ybas=("P0_bas","L30_bas","t4_bas",BB("ybas")),ybit=("P0_bit","L30_bit","t4_bit",B("ybit")),zay=("N_ayakta","bas_ayak4","w5_s",A),zorta=("N_orta","z_orta_bas","t5_orta",OO("zorta")),zbas=("N_bas","L30_bas","t5_bas",BB("zbas")),zbit=("N_bit","L30_bit","t5_bit",BT("zbit")))
kalan=0
for t in sys.argv[2:]:
    h,m=t[:-1],t[-1]; d,k,y,V=P[h]; E=[a for a in V if not var(f"{t}_{a}")]
    while E:
        if time.time()-T>SN-100: kalan+=len(E); break
        while float(sp.check_output([sys.executable,"bellek.py"]))<5 and time.time()-T<SN-100: print("bellek az, bekliyorum",flush=True); time.sleep(20)
        S,E=E[:4],E[4:]; e=dict(os.environ,ORNEK="16" if m=="C" else "10")
        if "ay" in h: e["ZEM"]="yok"
        sp.run(["bash","gor.sh",d+".npz",k+".npz",y,"son101"," ".join(f"{t}_{a}={V[a][0]}=arka7={V[a][1]}" for a in S)]+(["1"] if m=="G" else []),env=e); bad=[a for a in S if not var(f"{t}_{a}")]; print(t,S,"ÇİZİLMEDİ "+str(bad) if bad else "tamam",round(time.time()-T),flush=True)
print("KALAN",kalan)
