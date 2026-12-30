# bash tam.sh : iskelet -> et -> ortak el yeri -> üst gövde, irilik, kıvrım/temas (iki poz birlikte)
[ "$1" = son ] || { for p in bas orta; do (WC=2.5 python et2.py govde3.npz q_$p.npz f_$p.npz .017 6 1 > c/et_$p.log 2>&1; OLC=1 python duz3.py $p z_$p.npz > c/olc_$p.log 2>&1) & done; wait; tail -qn1 c/et_bas.log c/et_orta.log; python elyer.py | tee c/el.txt; }
read X Y _ < c/el.txt; export ELX=$X ELY=$Y
for p in bas orta; do (python duz3.py $p z_$p.npz > c/z_$p.log 2>&1 && python irilik2.py B 1 z_$p.npz zb_$p.npz >> c/z_$p.log 2>&1 && python kivrim.py zb_$p.npz B_$p.npz p_$p w_s >> c/z_$p.log 2>&1) & done; wait; grep -h "dirsek\|gevş\|ayak\|B kol-g\|Error" c/z_bas.log c/z_orta.log | cut -c1-230
python ice.py B_bas.npz B_orta.npz | grep "toplam\|boşluğu"
