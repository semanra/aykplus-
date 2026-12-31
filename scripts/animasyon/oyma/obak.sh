# bash obak.sh ETIKET DURUS.npz : dizler yukarıda kasık ve kıvrım, hep aynı kamera -> g/_ETIKET.png
e=$1; n=1000x800; export ORNEK=${ORNEK:-12}
V="${e}_1yanL=90:6:1.9:.2=arka7=$n ${e}_2kivrim=75:4:1.0:.14:-.02=arka7=$n ${e}_3kasik=0:20:1.7:.2=arka7=$n ${e}_4kasikc=0:35:1.1:.12:-.1=arka7=$n ${e}_5tam=-40:12:4.0:.36:-.15=arka7=$n ${e}_6arka=180:12:1.9:.2=arka7=$n"
bash gor.sh $2 z_orta_bas.npz ${3:-t_orta} g "$V" ${4-1}; python sayfa.py g/_$e.png 3 860 g/${e}_[1-6]*.png
