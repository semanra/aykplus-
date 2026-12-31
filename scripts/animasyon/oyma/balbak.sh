# bash balbak.sh ETIKET ayakta.npz YUZEYw [1] : baldır altı arkadan, çaprazlardan; uyluk içi önden ve arkadan
n=800x800; e=$1; ZEM=yok bash gor.sh $2 bas_ayak4.npz $3 g "${e}_1arka=180:3:1.6:.38=arka7=$n ${e}_2arkayakin=180:3:.8:.36:0:.12=arka7=$n ${e}_3dis=140:3:.9:.36:0:.12=arka7=$n ${e}_4ic=-150:3:.9:.36:0:.12=arka7=$n ${e}_5uyon=0:3:.8:.86=arka7=$n ${e}_6uyonalt=0:-14:.8:.84=arka7=$n ${e}_7uyarka=180:3:.8:.86=arka7=$n ${e}_8uyarkac=150:3:.9:.86=arka7=$n" $4
python sayfa.py g/_$e.png 4 640 g/${e}_[1-8]*.png
