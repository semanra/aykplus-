# bash kasbak.sh ETIKET DURUS.npz [KUTLE=1|""] [YUZEY=w2_s] : ayakta kasık arası, hep aynı kamera -> g/_ETIKET.png
e=$1; n=900x800; export ORNEK=${ORNEK:-10} ZEM=yok
V="${e}_1on=0:3:1.2:.88=arka7=$n ${e}_2onalt=0:-15:1.2:.86=arka7=$n ${e}_3arka=180:3:1.2:.88=arka7=$n ${e}_4arkacap=150:3:1.2:.88=arka7=$n ${e}_5tam=0:3:5.0:.885=arka7=700x1100 ${e}_6tamarka=180:3:5.0:.885=arka7=700x1100"
bash gor.sh $2 bas_ayak4.npz ${4:-w2_s} g "$V" $3; python sayfa.py g/_$e.png 4 640 g/${e}_[1-6]*.png
