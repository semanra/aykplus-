# bash hepsi70.sh 1|2|3 : 69-75 teslim çizimleri -> son70/
export ORNEK=${ORNEK:-16}; b=1200x900; n=1000x800
V='${p}${k}_on=0:9:4.0:.40:-.10=arka7=$b ${p}${k}_cap=-42:14:4.5:.36:-.12=arka7=$b ${p}${k}_yan=-90:7:4.0:.38:-.10=arka7=$b ${p}${k}_arka=180:12:4.0:.38:-.05=arka7=$b'
if [ $1 = 1 ]; then for p in bas orta bit; do k=; bash gor.sh B_$p.npz z_${p}_bas.npz p_$p son70 "$(eval echo $V)"; k=G; ORNEK=10 bash gor.sh B_$p.npz z_${p}_bas.npz p_$p son70 "$(eval echo $V)" 1; done; fi
if [ $1 = 2 ]; then
yb() { echo "$1_kalca=180:12:1.9:.2=arka7=$n $1_kasik=5:22:1.5:.2=arka7=$n $1_kasik2=40:18:1.6:.2=arka7=$n $1_diz=-118:14:1.7:.15:-.25=arka7=$n"; }
yo() { echo "$1_okalca=180:12:1.9:.2=arka7=$n $1_okasik=0:20:1.7:.2=arka7=$n $1_odiz=88:6:1.8:.27:-.25=arka7=$n $1_otopuk=-50:10:1.4:.12:-.5=arka7=$n"; }
bash gor.sh e63_B_bas.npz e63_z_bas_bas.npz e63_p_bas son70 "$(yb e)"; bash gor.sh B_bas.npz z_bas_bas.npz p_bas son70 "$(yb y)"
bash gor.sh e63_B_orta.npz e63_z_orta_bas.npz e63_p_orta son70 "$(yo e)"; bash gor.sh B_orta.npz z_orta_bas.npz p_orta son70 "$(yo y)"; fi
if [ $1 = 3 ]; then for q in "e D_0_B.npz e63_w_s" "y D_0_T.npz w_s"; do set -- $q; ZEM=yok bash gor.sh $2 bas_ayak4.npz $3 son70 "$1_aon=0:3:5.0:.885=arka7=900x1500 $1_ayan=-90:3:5.0:.885=arka7=900x1500 $1_aarka=180:3:5.0:.885=arka7=900x1500 $1_atopuk=165:8:1.2:.13=arka7=$n $1_akalca=-125:4:1.5:.98=arka7=$n"; done; fi
