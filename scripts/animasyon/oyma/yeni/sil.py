"""sil.py 1|2 [SIL] : SILINENLER_N.txt'teki yolları tek tek denetler; SIL yazılırsa ve hepsi geçerse siler. Joker yok."""
import sys,os
A=__import__("os").path.expanduser("~/Desktop/AYK-animasyon-deneme").replace("\\","/"); n=sys.argv[1]; Y=A+"/yeni/y/"
IZ={"1":[Y+a+"/" for a in "fn fp go f5 fo asama_eski k1 k2 kd o1 o2 o3 o4 o5 s1 s2 va".split()]+["C:/g/","C:/y/"],"2":[A+"/oyma-astra"+a+"/" for a in ["","2","3","4","5","6","76","84","93","101","111"]]+[A+"/squat-astra/",A+"/etiket-astra/"]}[n]
oku=lambda k:[l.split("\t") for l in open(f"{A}/SILINENLER_{k}.txt",encoding="utf8").read().split("\n") if "\t" in l]
L=oku(n); hepsi={q[1].lower() for k in "12" for q in oku(k)}; assert len(L)=={"1":304,"2":557}[n],len(L); h=[]
for q in L:
    b,p=int(q[0]),q[1]; r=os.path.realpath(p).replace("\\","/")
    if ".." in p or not any(p.startswith(i) for i in IZ) or r.lower()!=p.lower(): h.append(("yer",p)); continue
    if not os.path.isfile(p) or os.path.getsize(p)!=b: h.append(("boyut/yok",p)); continue
    if n=="2":
        e=q[2]
        if not p.lower().endswith((".npz",".npy")) or e.lower() in hepsi or not os.path.isfile(e) or os.path.getsize(e)!=b: h.append(("eş",p))
print("adım",n,len(L),"dosya",round(sum(int(q[0]) for q in L)/1e9,2),"GB, sorunlu",len(h),h[:5])
if sys.argv[2:]==["SIL"]:
    assert not h
    for q in L: os.chmod(q[1],0o666); os.remove(q[1])
    print("silindi",sum(not os.path.exists(q[1]) for q in L))
