# bash lbak.sh ETIKET DURUS BAS [KUTLE] : başlangıç, bütün gövde 4 açı
e=$1; n=1000x900; V="${e}_1arka=180:12:4.3:.40:-.05=arka7=$n ${e}_2capraz=145:12:4.3:.40:-.05=arka7=$n ${e}_3yan=90:7:4.3:.40:-.10=arka7=$n ${e}_4on=-30:12:4.3:.40:-.12=arka7=$n"
ORNEK=${ORNEK:-8} bash gor.sh $2 $3 t_bas g "$V" ${4-1}
