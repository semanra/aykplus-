# bash gbak.sh ETIKET poz.npz BAS YUZEY [1=düz gri] : beş görünüş, küçük
n=800x700; L=""; for v in cap=-42:14:4.0:.36:-.02 yan=90:7:3.6:.38:.0 arka=180:12:3.6:.38:.05 acap=140:14:3.6:.38:.05 yan2=-90:7:3.6:.38:.0 on=0:8:3.6:.38:.0; do L="$L $1_${v%%=*}=${v#*=}=arka7=$n"; done
ORNEK=${ORNEK:-6} bash gor.sh $2 $3 $4 g "$L" $5; F=""; for v in cap yan arka acap yan2 on; do F="$F g/$1_$v.png"; done; python sayfa.py g/_$1.png 3 640 $F
