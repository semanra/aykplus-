# bash belbak.sh ETIKET DURUS BAS YUZEY : bel ve sırt altı, ayakta (hep aynı kamera) -> g/_ETIKET.png
e=$1; n=900x800; export ORNEK=${ORNEK:-12} ZEM=yok
bash gor.sh $2 $3 $4 g "${e}_1arka=180:4:1.5:1.13=arka7=$n ${e}_2arkacap=145:4:1.5:1.13=arka7=$n ${e}_3yan=100:4:1.5:1.13=arka7=$n ${e}_4oncap=60:4:1.5:1.13=arka7=$n"; python sayfa.py g/_$e.png 4 640 g/${e}_[1-4]*.png
