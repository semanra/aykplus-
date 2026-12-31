# bash ic.sh HARF ayakta.npz YUZEY : sol ayağın gerçek iç yüzü (öbür bacak yalnız bu resim için kenara alınır) -> son84/HARFay{C,G}_f2ic.png
python - $2 <<'P'
import numpy as np,sys
D=np.load("D_0_B.npz")["P"]; K=np.load(sys.argv[1]); P=K["P"].copy(); P[(D[:,0]<0)&(D[:,2]<.45)&(abs(D[:,0])<.5)]+=np.array([-3,0,0],"f4"); np.savez("c/ic.npz",P=P,N=K["N"])
P
V="-90:3:1.15:.12:-.03:.12=arka7=900x720"; ZEM=yok ORNEK=14 bash gor.sh c/ic.npz bas_ayak4.npz $3 ${4:-son84} "$1ayC_f2ic=$V"; ZEM=yok ORNEK=10 bash gor.sh c/ic.npz bas_ayak4.npz $3 ${4:-son84} "$1ayG_f2ic=$V" 1
