# bash dizbak.sh ETIKET ayakta.npz bas.npz orta.npz YUZEYw YUZEYbas YUZEYorta [1] : diz kapağı ayakta (ön, dış çapraz, yan) ve bükülü
n=700x700; e=$1
ZEM=yok bash gor.sh $2 bas_ayak4.npz $5 g "${e}_1on=0:3:.95:.62=arka7=$n ${e}_2cap=35:4:.8:.62:0:.12=arka7=$n ${e}_3yan=90:3:.8:.62:0:.12=arka7=$n ${e}_4ciftuzak=0:3:2.2:.55=arka7=$n" $8
bash gor.sh $4 z_orta_bas.npz $7 g "${e}_5orta=0:20:1.3:.36:-.45:.0=arka7=$n ${e}_6ortayan=60:15:1.0:.40:-.42:.12=arka7=$n" $8
bash gor.sh $3 L30_bas.npz $6 g "${e}_7basR=-20:25:1.2:.12:-.5:-.25=arka7=$n ${e}_8basL=30:25:1.2:.12:-.4:.42=arka7=$n" $8
python sayfa.py g/_$e.png 4 620 g/${e}_[1-8]*.png
