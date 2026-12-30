# bash yakin.sh ONEK etiket : kusur kovalamak için büyük planlar (uyluk ön, sol uyluk dışı, boyun-omuz yanı, sağ kalça)
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
KATMAN=$W/$1_katman.npz BAS=$W/bas_ayak3.npz "$B" -b --factory-startup -P cok.py -- $W/B_din.npz $W/D_0.npz $W/$1_h.npy $W/t38 $2uyluk=0:2:2.9:.72=arka7=900x900 $2boyun=-70:5:2.0:1.45=arka7=900x900 2>&1 | grep -E "Traceback|Error:" -A6
KATMAN=$W/$1_katman.npz ZEMIN=.017 BAS=$W/bas_poz3.npz "$B" -b --factory-startup -P cok.py -- $W/B_din.npz $W/v_otur.npz $W/$1_h.npy $W/t38 $2soldis=60:12:2.2:.15=arka7=900x900 $2sagkal=-65:10:2.2:.22=arka7=900x900 2>&1 | grep -E "Traceback|Error:" -A6
python sayfa.py t38/$2yakin.png 2 1000 t38/$2uyluk.png t38/$2boyun.png t38/$2soldis.png t38/$2sagkal.png
