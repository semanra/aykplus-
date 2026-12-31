# bash kbak.sh ETIKET DURUS.npz [KUTLE=1|""] [YUZEY=t3_bas] : başlangıç (indirilmiş), kalça ve bel, hep aynı kamera -> g/_ETIKET.png
e=$1; n=1000x800; export ORNEK=${ORNEK:-10}
V="${e}_1arka=180:12:1.5:.14:0:-.08=arka7=$n ${e}_2alcak=180:2:1.3:.10:0:-.05=arka7=$n ${e}_3capL=140:14:1.9:.2=arka7=$n ${e}_4capR=-140:12:1.5:.14:0:-.1=arka7=$n ${e}_5yanR=-105:10:1.5:.14:0:-.1=arka7=$n ${e}_6yanL=90:8:1.9:.2=arka7=$n ${e}_7tam=180:12:4.0:.36:-.05=arka7=$n ${e}_8tamcap=145:12:4.0:.36:-.05=arka7=$n"
bash gor.sh $2 L30_bas.npz ${4:-t3_bas} g "$V" $3; python sayfa.py g/_$e.png 4 640 g/${e}_[1-8]*.png
