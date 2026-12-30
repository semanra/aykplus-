# bash ucisik.sh h.npy KLASOR onek : 6'nın kamerasından düz gri kütle, üç ışık (üst, yan, ön)
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p $2; K=$(python -c "import numpy as np; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load('p12.npz')['kam']))")
ZEMIN=${ZEM:-.017} BAS=$W/bas_poz3.npz "$B" -b --factory-startup -P cok.py -- $W/B_din.npz $W/${OTUR:-v_otur.npz} $W/$1 $W/$2 $3ust=$K=ust=1280x720 $3yan=$K=yan=1280x720 $3on=$K=on=1280x720 2>&1 | grep -E "Traceback|Error:" -A6
