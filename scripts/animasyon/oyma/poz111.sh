# bash poz111.sh ETIKET : başlangıç ve dizler yukarıda; yasla.py + el_bas.py -> y_bE / y_oE (gövde), H_bE / H_oE (el dahil). Ayarlar ortamdan: BA (başlangıç), OA (orta), BE, OE (el_bas ayarı)
e=$1; BA=${BA:-"S0=1.06 S1=1.35 OMUZ=6.5 YAT=19 SIRT=7 KIS=.945 UZ=1.015 DIRSEK=172 BOYUN=8"}; OA=${OA:-"S0=1.06 S1=1.35 OMUZ=6 YAT=15 SIRT=5 KIS=.98 UZ=1.01 DIRSEK=170 BOYUN=7"}
r=$(env $BA python yasla.py P0_bas.npz y_b$e.npz L30_bas.npz yb_b$e.npz) || exit 1; echo "$r"; a=$(echo "$r" | grep EL_BAS | cut -d" " -f2-)
env BOY=.2493 DIRSEK=172 ${BE:-X=1} python el_bas.py y_b$e.npz H_b$e.npz ${BH:-$a}
r=$(env $OA python yasla.py P0_orta.npz y_o$e.npz z_orta_bas.npz yb_o$e.npz) || exit 1; echo "$r"; a=$(echo "$r" | grep EL_BAS | cut -d" " -f2-)
env BOY=.2481 DIRSEK=170 ${OE:-X=1} python el_bas.py y_o$e.npz H_o$e.npz ${OH:-$a}
python elolc.py H_b$e.npz H_o$e.npz; python koltuk.py H_b$e.npz H_o$e.npz
