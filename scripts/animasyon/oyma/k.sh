# bash k.sh ETIKET DURUSdosya bas|orta YUZEY KLASOR : düz gri kalça/kasık bakışları (hep aynı kamera)
n=900x720; e=$1; p=$3; export ORNEK=${ORNEK:-8}
if [ $p = bas ]; then V="${e}_1arka=180:12:1.9:.2=arka7=$n ${e}_2arkaL=140:14:1.9:.2=arka7=$n ${e}_3arkaR=-140:14:1.9:.2=arka7=$n ${e}_4yanL=90:8:1.9:.2=arka7=$n ${e}_5yanR=-90:8:1.9:.2=arka7=$n ${e}_6kasik=5:22:1.6:.2=arka7=$n ${e}_7tam=150:12:4.0:.38:-.05=arka7=$n"
else V="${e}_1arka=180:12:1.9:.2=arka7=$n ${e}_2arkaL=140:14:1.9:.2=arka7=$n ${e}_4yanL=90:6:1.9:.2=arka7=$n ${e}_5capraz=50:14:1.9:.2=arka7=$n ${e}_6kasik=0:20:1.7:.2=arka7=$n ${e}_7tam=150:12:4.0:.38:-.05=arka7=$n"; fi
bash gor.sh $2 z_${p}_bas.npz $4 $5 "$V" ${6-1}
