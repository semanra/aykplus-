# bash gor.sh DURUS BAS ONEK CIKTI_KLASOR "ad=aci:yuk:uzak:z[:y]=arka7=GxY ..." [KUTLE] : kilitli tek çizim
. ./son_ayar.sh; W="$(pwd -W)"; mkdir -p $4; [ -n "$6" ] && { unset OZ DUNYA ANA DOL DOLZ ANAZ ANAY POZ TON; export KUTLE=1; } || export KATMAN=$W/$3_katman.npz
[ "$ZEM" = yok ] || export ZEMIN=${ZEM:--.0005}
BAS=$W/$2 bash ../blender_kilit.sh "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P cok.py -- $W/B_din.npz $W/$1 $W/$3_h.npy $W/$4 $5 2>&1 | grep -E "Traceback|Error:" -A8
