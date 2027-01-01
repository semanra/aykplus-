# bash omuzbak.sh ETIKET poz.npz BAS YUZEY [1=düz gri] : omuz, koltuk altı, sırt, kol yakından (sekiz görünüş)
n=760x700; L=""; for v in on=0:6:2.0:.44:.03 sirt=180:10:2.0:.42:.05 Rcap=-40:8:1.5:.40:.04:-.2 Lcap=40:8:1.5:.40:.04:.2 Ryan=-90:5:1.6:.36:.05 Lyan=90:5:1.6:.36:.05 Rarka=-145:8:1.5:.38:.06:-.18 Larka=145:8:1.5:.38:.06:.18; do L="$L $1_${v%%=*}=${v#*=}=arka7=$n"; done
ORNEK=${ORNEK:-8} bash gor.sh $2 $3 $4 g "$L" $5; F=""; for v in on sirt Ryan Lyan Rcap Lcap Rarka Larka; do F="$F g/$1_$v.png"; done; python sayfa.py g/_$1.png 4 500 $F
