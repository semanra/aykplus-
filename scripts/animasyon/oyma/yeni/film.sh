# bash film.sh is.json : ortamı kurar, tek Blender oturumunda bütün kareleri çizer
. ./son_ayar.sh; W="$(pwd -W)"; export KATMAN=$W/w5_s_katman.npz LIFN=lif.npz LIFS=lif_bir.npz ZEMIN=-.0005
[ -n "$SEKIL" ] && export LIFSON=$W/bir.npy
bash ../blender_kilit.sh "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P film_b.py -- $1 2>&1 | grep -E "Traceback|Error:" -A8
