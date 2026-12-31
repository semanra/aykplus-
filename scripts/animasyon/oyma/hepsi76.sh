# bash hepsi76.sh HARF ONEK : teslim çizimleri -> son76/ (HARF e|o|a ; ONEK eski/es | opus/op | astra/as) ; ONEK_bas/orta/bit.npz okunur, yüzey hep 63-68'in t_ dosyaları
s=$1; b=1200x900; n=1000x800
for p in bas orta bit; do
 V="${s}${p}K_cap=-42:14:4.5:.36:-.12=arka7=$b ${s}${p}K_yan=-90:7:4.0:.38:-.10=arka7=$b ${s}${p}K_arka=180:12:4.0:.38:-.05=arka7=$b"
 if [ $p = bas ]; then Y="${s}${p}K_y1arka=180:12:1.9:.2=arka7=$n ${s}${p}K_y2capraz=140:14:1.9:.2=arka7=$n ${s}${p}K_y3yan=90:8:1.9:.2=arka7=$n ${s}${p}K_y4yanR=-90:8:1.9:.2=arka7=$n ${s}${p}K_y5kasik=5:22:1.6:.2=arka7=$n ${s}${p}K_y6kasikc=35:30:1.3:.2:-.05=arka7=$n"
 elif [ $p = orta ]; then Y="${s}${p}K_y1arka=180:12:1.9:.2=arka7=$n ${s}${p}K_y2capraz=140:14:1.9:.2=arka7=$n ${s}${p}K_y3yan=90:6:1.9:.2=arka7=$n ${s}${p}K_y4oncapraz=50:14:1.9:.2=arka7=$n ${s}${p}K_y5kasik=0:20:1.7:.2=arka7=$n ${s}${p}K_y6kasikc=0:35:1.1:.12:-.1=arka7=$n"; else Y=; fi
 ORNEK=16 bash gor.sh $2_$p.npz z_${p}_bas.npz t_$p son76 "$(echo $V $Y | sed 's/K_/C_/g')"; ORNEK=10 bash gor.sh $2_$p.npz z_${p}_bas.npz t_$p son76 "$(echo $V $Y | sed 's/K_/G_/g')" 1
done
