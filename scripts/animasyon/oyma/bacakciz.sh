# bash bacakciz.sh ONEK ETIKET [aci...] : tek bacak, sekiz yön, 1000x2000
. ./son_ayar.sh; W="$(pwd -W)"; o=$1; e=$2; shift 2; L=""; for a in ${@:-0 -45 -90 -135 180 90 45}; do L="$L ${e}_$a=$a:0:2.9:.47=arka7=1000x2000"; done
KATMAN=$W/${o}_katman.npz ORNEK=${ORNEK:-16} "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P cok.py -- $W/B_din.npz $W/bacak.npz $W/${o}_h.npy $W/c $L 2>&1 | grep -E "Traceback|Error:" -A6
