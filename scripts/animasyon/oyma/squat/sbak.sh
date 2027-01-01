# bash sbak.sh ETIKET poz.npz BAS YUZEY [1=düz gri] : squat, altı görünüş
n=800x900; L=""; for v in cap=-42:10:4.1:.66:-.08 yan=90:5:4.1:.66:-.12 arka=180:8:4.1:.66:.0 acap=140:10:4.1:.66:.0 yan2=-90:5:4.1:.66:-.12 on=0:6:4.1:.66:.0; do L="$L $1_${v%%=*}=${v#*=}=arka7=$n"; done
ORNEK=${ORNEK:-6} bash gor.sh $2 $3 $4 g "$L" $5; F=""; for v in cap yan arka acap yan2 on; do F="$F g/$1_$v.png"; done; python sayfa.py g/_$1.png 3 600 $F
