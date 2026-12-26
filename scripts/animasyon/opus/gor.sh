# bash gor.sh ÖNEK "tarifler" : düz görünüş çizer, gri zemine koyar
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; BF="C:/Users/aykaraali/Desktop/AYK-animasyon-deneme/3d-figur/ayk.blend"; W="$(cygpath -m "$PWD")"
"$BL" -b "$BF" -P $W/ortho2.py -- $W $1 "$2" 1536 > c_gor.log 2>&1; grep -E "Error:|Traceback|line [0-9]" c_gor.log | head -5
python - "$1" "$2" <<'P'
import cv2,sys
for t in sys.argv[2].split(","):
    a=sys.argv[1]+"_"+t.split(":")[0]; i=cv2.imread(a+".png",-1).astype(float); al=i[...,3:]/255; cv2.imwrite(a+"_g.png",(i[...,:3]*al+128*(1-al)).astype('u1'))
P
