# bash acilar.sh h.npy KLASOR onek : oturuşta (6'nın kamerası, sağ, sol, arka) ve ayakta (ön, sağ, sol, arka); DUZ=1 / KUTLE=1 / DOKU... ortamdan. HIZ=1 küçük ve hızlı.
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p $2; K=$(python -c "import numpy as np; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load('p12.npz')['kam']))"); i=${ISIK2:-arka7}; g=${G:-900}
o() { "$B" -b --factory-startup -P cok.py -- $W/B_din.npz "$@" 2>&1 | grep -E "Traceback|Error" -A6; }
ZEMIN=${ZEM:-.017} BAS=$W/bas_poz3.npz o $W/${OTUR:-v_otur.npz} $W/$1 $W/$2 $3otur6=$K=$i=$((g*16/9))x$g $3otursag=-65:6:3.6:.40=$i=${g}x$g $3otursol=65:6:3.6:.40=$i=${g}x$g $3oturarka=180:8:3.6:.40=$i=${g}x$g &
[ -n "$SIRALI" ] && wait
BAS=$W/bas_ayak3.npz o $W/${AYAK:-D_0.npz} $W/$1 $W/$2 $3on=0:3:6.2:.86=$i=${g}x$g $3sag=-90:3:6.2:.86=$i=${g}x$g $3sol=90:3:6.2:.86=$i=${g}x$g $3arka=180:3:6.2:.86=$i=${g}x$g
wait
