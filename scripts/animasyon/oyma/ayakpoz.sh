# bash ayakpoz.sh ETIKET bas|orta DURUS [KUTLE] : oturuşta ayaklar yakından + bütün
e=$1; p=$2; n=900x720; export ORNEK=${ORNEK:-8}
if [ $p = bas ]; then L=":.07:-.76:.20"; R=":.07:-.03:-.65"; V="${e}_1Lon=-10:18:1.2$L=arka7=$n ${e}_2Ltaban=-75:14:1.2$L=arka7=$n ${e}_3Lsirt=80:25:1.2$L=arka7=$n ${e}_4Rtaban=-150:16:1.3$R=arka7=$n ${e}_5Rdis=-60:18:1.3$R=arka7=$n ${e}_6Rsirt=20:22:1.3$R=arka7=$n"
V=$(echo "$V" | sed "s/:.07:-.76:.20/:.07:-.76:-.18/g"); [ "$AY" ] && V="${e}_7tam=0:14:4.2:.35:-.15=arka7=$n"
else V="${e}_1dis=-90:8:1.3:.07:-.78:-.12=arka7=$n ${e}_2on=-20:20:1.3:.07:-.78:0=arka7=$n ${e}_3arka=180:10:1.3:.09:-.76:.12=arka7=$n ${e}_4ic=-65:12:1.2:.07:-.78:.12=arka7=$n ${e}_5capraz=140:14:1.3:.08:-.76:.12=arka7=$n ${e}_6tam=-40:12:4.2:.35:-.2=arka7=$n"; fi
bash gor.sh $3 z_${p}_bas.npz t_$p g "$V" ${4-1}
