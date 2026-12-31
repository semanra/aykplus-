# bash hepsi84.sh HARF ayakta.npz YUZEYayakta bas.npz orta.npz bit.npz YUZEYon [BASbas BASbit] : teslim çizimleri -> son84/ (HARF e|y|l) ; YUZEYon_bas/orta/bit
s=$1; Y=$7; b=1200x900; n=1000x800; f=900x720; export ORNEK
for m in C G; do [ $m = G ] && { k=1; ORNEK=10; } || { k=; ORNEK=16; }
 if [ "$2" != - ]; then
 ZEM=yok bash gor.sh $2 bas_ayak4.npz $3 son84 "${s}ay${m}_on=0:3:5.0:.885=arka7=900x1500 ${s}ay${m}_yan=-90:3:5.0:.885=arka7=900x1500 ${s}ay${m}_arka=180:3:5.0:.885=arka7=900x1500 ${s}ay${m}_f1arka=180:4:1.15:.12:.03=arka7=$f ${s}ay${m}_f2ic=-90:3:.95:.10:-.03:.32=arka7=$f ${s}ay${m}_f3dis=90:3:1.15:.12:.0=arka7=$f ${s}ay${m}_f4on=0:10:1.15:.12:-.05=arka7=$f ${s}ay${m}_f5alt=180:-75:1.25:.0:-.03=arka7=$f ${s}ay${m}_f6capraz=145:10:1.15:.12:.03=arka7=$f" $k; fi
 for p in bas orta bit; do case $p in bas) d=$4; h=${8:-z_bas_bas.npz};; orta) d=$5; h=z_orta_bas.npz;; bit) d=$6; h=${9:-z_bit_bas.npz};; esac; [ $d = - ] && continue
 V="${s}${p}${m}_cap=-42:14:4.5:.36:-.12=arka7=$b ${s}${p}${m}_yan=90:7:4.0:.38:-.10=arka7=$b ${s}${p}${m}_arka=180:12:4.0:.38:-.05=arka7=$b"
 L=":.07:-.76:-.18"; R=":.07:-.03:-.65"
 [ $p = bas ] && V="$V ${s}${p}${m}_a1=-10:18:1.2$L=arka7=$f ${s}${p}${m}_a2=-75:14:1.2$L=arka7=$f ${s}${p}${m}_a3=80:25:1.2$L=arka7=$f ${s}${p}${m}_a4=-150:16:1.3$R=arka7=$f ${s}${p}${m}_a5=20:22:1.3$R=arka7=$f ${s}${p}${m}_h1=180:12:1.5:.14:0:-.08=arka7=$n ${s}${p}${m}_h2=-140:12:1.5:.14:0:-.1=arka7=$n ${s}${p}${m}_h3=-105:10:1.5:.14:0:-.1=arka7=$n ${s}${p}${m}_h4=180:12:1.9:.2=arka7=$n ${s}${p}${m}_h5=140:14:1.9:.2=arka7=$n ${s}${p}${m}_h6=5:22:1.6:.2=arka7=$n ${s}${p}${m}_h7=90:8:1.9:.2=arka7=$n"
 [ $p = orta ] && V="$V ${s}${p}${m}_a1=-90:8:1.3:.07:-.78:-.12=arka7=$f ${s}${p}${m}_a2=-20:20:1.3:.07:-.78:0=arka7=$f ${s}${p}${m}_a3=140:14:1.3:.08:-.76:.12=arka7=$f ${s}${p}${m}_k1=90:6:1.9:.2=arka7=$n ${s}${p}${m}_k2=75:4:1.0:.14:-.02=arka7=$n ${s}${p}${m}_k3=0:20:1.7:.2=arka7=$n ${s}${p}${m}_k4=0:35:1.1:.12:-.1=arka7=$n ${s}${p}${m}_k5=180:12:1.9:.2=arka7=$n"
 bash gor.sh $d $h ${Y}_$p son84 "$V" $k; done; done
