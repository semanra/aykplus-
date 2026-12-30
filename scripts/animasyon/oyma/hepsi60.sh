# bash hepsi60.sh 1|2 : teslim çizimleri -> son60/ (sırayla; tek Blender)
export ORNEK=${ORNEK:-20}; b=1300x1000; n=1000x800; mkdir -p son60
if [ $1 = 1 ]; then
for p in ${POZ_L:-bas orta bit}; do bash gor.sh B_$p.npz z_${p}_bas.npz p_$p son60 "${p}_on=0:9:4.0:.40:-.12=arka7=$b ${p}_cap=-42:14:4.0:.38:-.12=arka7=$b"; done
ZEM=yok bash gor.sh D_0_B.npz bas_ayak4.npz w_s son60 "on=0:3:5.0:.885=arka7=900x1500 yan=-90:3:5.0:.885=arka7=900x1500 arka=180:3:5.0:.885=arka7=900x1500"
else
ZEM=yok bash gor.sh D_0_B.npz bas_ayak4.npz w_s son60 "omuz=0:12:1.7:1.42=arka7=$n koltuk=-35:4:1.5:1.36=arka7=$n"
bash gor.sh B_bas.npz z_bas_bas.npz p_bas son60 "bas_kas=5:22:1.35:.21=arka7=$n bas_diz=-60:16:2.0:.20:-.1=arka7=$n bas_kol=-30:4:1.4:.48=arka7=$n bas_et=-150:14:1.9:.22=arka7=$n"
bash gor.sh B_orta.npz z_orta_bas.npz p_orta son60 "orta_diz=85:3:1.8:.28:-.15=arka7=$n orta_kas=-14:30:1.6:.27=arka7=$n orta_kol=-30:4:1.5:.45=arka7=$n"
cp ../oyma/yedek_irilik/v_otur_B.npz eskiO.npz; chmod u+w eskiO.npz
bash gor.sh eskiO.npz bas_poz4.npz x_s son60 "e_kas=5:22:1.35:.26=arka7=$n e_diz=-60:16:2.0:.22:-.1=arka7=$n e_kol=-30:4:1.4:.53=arka7=$n e_et=-150:14:1.9:.27=arka7=$n"
fi
