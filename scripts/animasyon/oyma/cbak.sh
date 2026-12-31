# bash cbak.sh ETIKET YUZEYon : başlangıç, çizgili, sağ kalça -> g/_ETIKET.png (hep aynı kamera; şimdiki: bash cbak.sh c0 t_bas)
e=$1; n=1000x800; export ORNEK=${ORNEK:-14}; P=y/T0L.npz
bash gor.sh ${3:-T0_bas.npz} ${4:-z_bas_bas.npz} $2 g "${e}_1arka=180:12:1.5:.14:.0:-.08=arka7=$n ${e}_2caprazR=-140:12:1.5:.14:0:-.1=arka7=$n ${e}_3yanR=-105:10:1.5:.14:0:-.1=arka7=$n ${e}_4uzak=180:12:4.0:.38:-.05=arka7=1200x900"; python sayfa.py g/_$e.png 4 640 g/${e}_[1-4]*.png
