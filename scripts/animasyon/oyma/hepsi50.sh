# bash hepsi50.sh : tek figürün bütün son resimleri, sırayla (aynı anda tek Blender)
AB=b D6=d6b.png python bir.py tek v_g kutle_c.npy t38/sil_a.npy && python yuzey.py v_g w_s || exit 1
. ./son_ayar.sh; W="$(pwd -W)"; S=$W/son50
C() { KATMAN=$W/w_s_katman.npz BAS=$W/$1 ORNEK=24 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P cok.py -- $W/B_din.npz $W/$2 $W/w_s_h.npy $S "${@:3}" 2>&1 | grep -E "Traceback|Error:" -A6; }
BASP=bas_poz4.npz BOY=2880x1620 ORNEK=40 bash ab.sh w_s son50 buyuk
C bas_ayak4.npz D_0.npz on=0:3:5.2:.86=arka7=900x900 yan=-90:3:5.2:.86=arka7=900x900 arka=180:3:5.2:.86=arka7=900x900 topuk=180:4:1.5:.14=arka7=900x700
C bas_ara1.npz ara1.npz r1=-35:5:5.0:.80=arka7=900x900 r1b=145:5:5.0:.80=arka7=900x900 r1y=-35:5:1.9:.45=arka7=900x900
C bas_ara2.npz ara2.npz r2=-35:5:4.4:.60=arka7=900x900 r2b=145:5:4.4:.60=arka7=900x900 r2y=30:5:1.9:.55=arka7=900x900
ZEMIN=.017 C bas_poz4.npz v_otur.npz otursag=-65:6:3.6:.40=arka7=900x900 otursol=65:6:3.6:.40=arka7=900x900 oturarka=180:8:3.6:.40=arka7=900x900
date +%H:%M; ls son50
