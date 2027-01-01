# bash ciz.sh DURUS BAS YUZEY MASKE|- "ad=kamera=arka7=GxY ..." : r/ çizgili resim + r/m_ maske (m/MASKE.npy). Ortam: BAR="y,z", ZEM=yok|değer, ORNEK, YALNIZ=maske
W="$(pwd -W)"; [ "$YALNIZ" = maske ] || ORNEK=${ORNEK:-10} bash gor.sh $1 $2 $3 r "$5"
[ "$4" = - ] && exit; Z=${ZEM:--.0005}; [ "$ZEM" = yok ] && unset Z; ZEMIN=$Z bash ../blender_kilit.sh "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P renkcek.py -- B_din.npz $1 $3_h.npy m/$4.npy $2 $W/r $(for x in $5; do echo m_$x; done) 2>&1 | grep -E "Traceback|Error" -A6
