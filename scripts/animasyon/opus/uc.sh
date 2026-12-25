# bash iki.sh et poz çıktı kareler açılar boy örnek
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; BF="C:/Users/aykaraali/Desktop/AYK-animasyon-deneme/3d-figur/ayk.blend"; W="$(cygpath -m "$PWD")"
"$BL" -b "$BF" -P $W/ciz3.py -- $W/$1 $W/$2 $W/$3 $4 $5 $6 $7 > c_$3.log 2>&1; grep -E "Error:|Traceback|  File" c_$3.log | head -5
