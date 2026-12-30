# bash gri.sh ETIKET : iki pozun düz gri kontrolü
for p in bas orta; do bash gor.sh B_$p.npz z_${p}_bas.npz w_s c "$1_${p}1=0:10:4.2:.38=ust=900x650 $1_${p}2=-42:14:4.2:.38=ust=900x650 $1_${p}3=160:12:2.4:.22=ust=900x650 $1_${p}4=20:22:1.8:.2=ust=900x650 $1_${p}5=88:6:2.6:.28:-.2=ust=900x650 $1_${p}6=-120:10:2.4:.2:-.1=ust=900x650" 1; done
python sayfa.py c/$1.png 3 850 c/$1_bas{1,2,3,4,5,6}.png c/$1_orta{1,2,3,4,5,6}.png
