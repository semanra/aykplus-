# bash ciz9.sh AD DURUS.npz BAS.npz YUZEY_ONEK MASKE "ad=kamera=arka7=GxY ..." : r/ ışıksız çizgili resim + m_ maske geçişi (aynı kamera)
W="$(pwd -W)"; cd ../oyma111; [ "$7" = maske ] || ORNEK=${ORNEK:-10} bash gor.sh ../$2 ../$3 $4 ../isik90/r "$6"
Z=.017; [ "$ZEM" = yok ] && unset Z; ZEMIN=$Z bash ../blender_kilit.sh "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P renkcek.py -- B_din.npz ../$2 $4_h.npy ../isik90/m/$5.npy ../$3 $W/r $(for x in $6; do echo m_$x; done) 2>&1 | grep -E "Traceback|Error" -A6
