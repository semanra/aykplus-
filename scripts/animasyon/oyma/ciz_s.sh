# bash ciz_k.sh y.npz p.npz cikti genislik pozlama : ince ağ + kareden oyma + çizim
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; K=$(python -c "import numpy as np,sys; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load(sys.argv[1])['kam']))" $2); g=${4:-1280}
if [ -z "$HIZLI" ]; then
python - $2 <<'P'
import numpy as np,sys
G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; M=np.load(sys.argv[1])["M"][-1][B.index("head")]; H=np.load("bas.npz"); np.savez("bas_poz.npz",V=(H["V"]@M[:3,:3].T+M[:3,3]).astype("f4"),F=H["F"])
P
"$B" -b --factory-startup -P ag.py -- $W/$1 $W/govde2.npz $W/govde2.npz $W/Y 4 -.2 3 0 2>&1 | grep Error
python uyarla.py B_din.npz Y_0.npz B_h_el.npy uY.npz uY_h.npy
fi
python duzle.py uY.npz $2 uD.npz
python kare.py uD.npz $2 uY_h.npy uK_h.npy uK_w.npy; [ -f kutle.py ] && python kutle.py uD.npz $2 uK_h.npy uK_h.npy uK_w.npy
python kaldir.py uD.npz uZ.npz
DOKU=$W/uK DOKU_RESIM=$W/doku.png BAS=$W/bas_poz.npz "$B" -b --factory-startup -P ciz.py -- $W/B_din.npz $W/uZ.npz $W/uK_h.npy $W/$3 $K $g $((g*9/16)) 32 -.6 3 ${5:--.45} 0 2>&1 | grep -E "Traceback|Error:"
