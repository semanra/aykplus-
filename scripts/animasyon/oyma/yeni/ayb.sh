# bash ayb.sh ETIKET poz BAS YUZEY [1] : ayakta ön, yan, arka, çapraz (aynı kamera)
n=620x1100; L=""; for v in on=0:4:5.4:.92:0 yan=90:4:5.4:.92:0 arka=180:4:5.4:.92:0 cap=-35:8:5.4:.92:0; do L="$L $1_${v%%=*}=${v#*=}=arka7=$n"; done
ZEM=yok ORNEK=${ORNEK:-6} bash gor.sh $2 $3 $4 g "$L" $5; python sayfa.py g/_$1.png 4 480 g/$1_on.png g/$1_yan.png g/$1_arka.png g/$1_cap.png
