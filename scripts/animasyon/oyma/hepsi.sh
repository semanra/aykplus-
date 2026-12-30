. ./son_ayar.sh; W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; o() { "$B" -b --factory-startup -P cok.py -- $W/B_din.npz "$@" 2>&1 | grep -E "Traceback|Error:" -A6; }
(BOY=3200x1800 ORNEK=48 bash ab.sh v_b t38/son buyuk; BOY=1920x1080 ORNEK=24 bash ab.sh v_t t38/son tek) &
(ORNEK=24 KATMAN=$W/v_t_katman.npz BAS=$W/bas_ayak3.npz o $W/D_0.npz $W/v_t_h.npy $W/t38/son son_on=0:3:5.2:.86=arka7=900x900 son_sag=-90:3:5.2:.86=arka7=900x900 son_arka=180:3:5.2:.86=arka7=900x900 yuz_yan=-90:3:.95:1.70=arka7=700x700
ORNEK=24 KATMAN=$W/v_b_katman.npz ZEMIN=.017 BAS=$W/bas_poz3.npz o $W/v_otur.npz $W/v_b_h.npy $W/t38/son son_otursag=-65:6:3.6:.40=arka7=900x900 son_otursol=65:6:3.6:.40=arka7=900x900 son_oturarka=180:8:3.6:.40=arka7=900x900
unset OZ DUNYA ANA DOL DOLZ ANAZ ANAY POZ TON; KUTLE=1 bash ucisik.sh v_b_h.npy t38/son gri_ 2>&1 | grep -E "Traceback|Error:" -A6) & wait; date +%H:%M; ls t38/son
