# bash bak.sh ETIKET bas|orta [ek bakış] : uygula + düz gri
python uygula.py y/$1.npz $2 y/B_$1.npz; bash k.sh $1 y/B_$1.npz $2 temel63/p_$2 g
n=900x720; [ $2 = orta ] && ORNEK=8 bash gor.sh y/B_$1.npz z_orta_bas.npz temel63/p_orta g "$1_8k=0:35:1.1:.12:-.1=arka7=$n" 1; [ $2 = bas ] && ORNEK=8 bash gor.sh y/B_$1.npz z_bas_bas.npz temel63/p_bas g "$1_8k=35:30:1.3:.2:-.05=arka7=$n" 1
python sayfa.py g/_$1.png $([ $2 = bas ] && echo 4 || echo 3) 640 g/$1_[1-9]*.png; date +%H:%M
