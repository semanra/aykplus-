# bash ayakbak.sh ETIKET DURUS.npz [KUTLE=1|""] [YUZEY=w_s] : ayakta duran figürün ayakları, hep aynı kamera -> g/ETIKET_*.png + g/_ETIKET.png
e=$1; n=900x720; export ORNEK=${ORNEK:-10} ZEM=yok; bash ../blender_kilit.sh true
V="${e}_1arka=180:4:1.15:.12:.03=arka7=$n ${e}_2capraz=145:10:1.15:.12:.03=arka7=$n ${e}_3dis=90:3:1.15:.12:.0=arka7=$n ${e}_4ic=-90:3:1.15:.12:.0=arka7=$n ${e}_5on=0:10:1.15:.12:-.05=arka7=$n ${e}_6alt=180:-75:1.25:.0:-.03=arka7=$n ${e}_7tam=180:3:5.0:.885=arka7=700x1100 ${e}_8tamyan=90:3:5.0:.885=arka7=700x1100"
bash gor.sh $2 bas_ayak4.npz ${4:-w_s} g "$V" $3; python sayfa.py g/_$e.png 4 640 g/${e}_[1-8]*.png
