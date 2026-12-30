# bash sec_ciz.sh HARF [oranlar] : bir seçeneğin bütün resimleri -> sec/
. ./son_ayar.sh; W="$(pwd -W)"; e=$1; s=""; [ $e = A ] || s=_$e; mkdir -p sec; o=${ORNEK:-20}; K=$(python -c "import numpy as np; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load('p12.npz')['kam']))"); X="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
C() { ORNEK=$o "$X" -b --factory-startup -P cok.py -- $W/B_din.npz "$@" 2>&1 | grep -E "Traceback|Error:" -A6; }
b=${BY:-900x1500}; h=$W/w_s_h.npy
KATMAN=$W/w_s_katman.npz BAS=$W/bas_ayak4.npz C $W/D_0$s.npz $h $W/sec on_$e=0:3:5.0:.885=arka7=$b yan_$e=-90:3:5.0:.885=arka7=$b arka_$e=180:3:5.0:.885=arka7=$b
KATMAN=$W/w_s_katman.npz ZEMIN=.017 BAS=$W/bas_poz4.npz C $W/v_otur$s.npz $h $W/sec otur_$e=$K=arka7=${BO:-1600x900}
[ -n "$GRI" ] && { unset OZ DUNYA ANA DOL DOLZ ANAZ ANAY POZ TON; KUTLE=1 BAS=$W/bas_ayak4.npz C $W/D_0$s.npz $h $W/sec gon_$e=0:3:5.0:.885=ust=$b; KUTLE=1 ZEMIN=.017 BAS=$W/bas_poz4.npz C $W/v_otur$s.npz $h $W/sec got_$e=$K=ust=${BO:-1600x900}; }
