# bash elbak.sh ETIKET poz.npz BAS YUZEY "sol sağ el merkezleri: x,y x,y" [1=düz gri] : iki el arkadan, dıştan yandan, üstten, içten
. /dev/null; n=700x600; L=""; for q in $5; do x=${q%,*}; y=${q#*,}; case $x in -*) h=R; o=-90; i=90;; *) h=L; o=90; i=-90;; esac; T=".06:$y:$x"; L="$L $1$h"_arka"=180:14:.62:$T=arka7=$n $1$h"_dis"=$o:9:.62:$T=arka7=$n $1$h"_ust"=180:70:.7:$T=arka7=$n $1$h"_ic"=$i:12:.62:$T=arka7=$n"; done
bash gor.sh $2 $3 $4 g "$L" $6; F=""; for h in L R; do for v in arka dis ust ic; do F="$F g/$1${h}_$v.png"; done; done; python sayfa.py g/_$1.png 4 620 $F
