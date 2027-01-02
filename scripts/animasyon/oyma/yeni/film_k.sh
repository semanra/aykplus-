# bash film_k.sh is.json : EEVEE film hattı (film_k.py)
. ./son_ayar.sh; W="$(pwd -W)"; export KATMAN=$W/w5_s_katman.npz LIFN=lif.npz LIFS=lif_bir.npz ZEMIN=
bash ../blender_kilit.sh "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P film_k.py -- $1 2>&1 | grep -E "^KARE|^FILM|^AYGIT|Traceback|Error|rror:"
