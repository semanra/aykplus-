# bash acik.sh bas|orta ETIKET [DURUS ONEK] : kıvrım yakın planları + genel iki açı
d=${3:-B_$1.npz}; o=${4:-p_$1}
if [ $1 = bas ]; then A="kn=35:14:1.35:.20=arka7=900x700:kas=5:22:1.25:.22=arka7=900x700:arka=160:10:2.6:.30=arka7=900x700:dizR=-150:16:1.5:.16=arka7=900x700:on=0:10:4.2:.42=arka7=900x700:capraz=-40:14:4.2:.40=arka7=900x700"
else A="kn=78:4:1.7:.28=arka7=900x700:kas=-25:26:1.5:.28=arka7=900x700:arka=160:10:2.6:.30=arka7=900x700:dizR=-90:3:1.8:.30=arka7=900x700:on=0:10:4.4:.40:-.15=arka7=900x700:capraz=-40:14:4.4:.38:-.15=arka7=900x700"; fi
L=$(echo "$A" | sed -E "s/=arka7=([0-9x]+):?/=arka7=\1 /g; s/(^| )([a-zA-Z]+)=/\1$2_$1_\2=/g")
bash gor.sh $d z_$1_bas.npz $o c "$L"; python sayfa.py c/$2_$1.png 3 850 c/$2_$1_{kn,kas,arka,dizR,on,capraz}.png
