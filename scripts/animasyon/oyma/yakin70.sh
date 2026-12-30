# bash yakin.sh ETIKET : çizgili yakın bakışlar
bash gor.sh B_bas.npz z_bas_bas.npz p_bas c "b_y1=160:12:1.7:.15=ust=1100x800 b_y2=15:22:1.5:.15=ust=1100x800 b_y3=40:18:1.4:.15=ust=1100x800 b_y4=-120:14:1.6:.15:-.25=ust=1100x800"
bash gor.sh B_orta.npz z_orta_bas.npz p_orta c "o_y1=0:8:1.3:.12=ust=1100x800 o_y2=0:22:1.6:.18=ust=1100x800 o_y3=-88:8:1.7:.25:-.2=ust=1100x800 o_y4=-50:10:1.3:.1:-.55=ust=1100x800"
python sayfa.py c/$1.png 3 850 c/b_y{1,2,3,4}.png c/o_y{1,2,3,4}.png
