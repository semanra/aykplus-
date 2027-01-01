# bash syakin.sh ETIKET poz.npz BAS YUZEY [1=düz gri] : squat yakın: kalça arka, kalça yan, kasık ön, kasık alt; omuz ön çapraz, koltuk altı yan, omuz arka, bilek/topuk
n=760x700; L=""; for v in k1=180:2:1.5:.60:.1 k2=130:5:1.4:.60:.05 k3=0:0:1.3:.60:-.1 k4=90:3:1.5:.60:.0 o1=-35:8:1.5:1.0:-.15 o2=90:0:1.5:.98:-.15 o3=150:12:1.6:1.0:-.05 a1=110:8:1.1:.16:-.03:.15; do L="$L $1_${v%%=*}=${v#*=}=arka7=$n"; done
ORNEK=${ORNEK:-8} bash gor.sh $2 $3 $4 g "$L" $5; F=""; for v in k1 k2 k3 k4 o1 o2 o3 a1; do F="$F g/$1_$v.png"; done; python sayfa.py g/_$1.png 4 500 $F
