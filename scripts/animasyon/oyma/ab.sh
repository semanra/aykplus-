# bash ab.sh ONEK KLASOR etiket : 6'nın kamerasından tek son çizim (katmanlı)
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p $2; K=$(python -c "import numpy as np; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load('p12.npz')['kam']))")
KATMAN=$W/$1_katman.npz ZEMIN=${ZEM:-.017} BAS=$W/${BASP:-bas_poz3.npz} "$B" -b --factory-startup -P cok.py -- $W/B_din.npz $W/${OTUR:-v_otur.npz} $W/$1_h.npy $W/$2 $3=$K=arka7=${BOY:-1600x900} 2>&1 | grep -E "Traceback|Error:" -A8
