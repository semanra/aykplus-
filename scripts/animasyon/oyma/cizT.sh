# bash cizT.sh e.npz p.npz cikti [genislik] [zemin] [pozlama] : bütün vücut, 6 numaranın kamerası
W="$(pwd -W)"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
K=$(python -c "import numpy as np,sys; p=np.load(sys.argv[1])['kam']; print('k6:%.2f:%.5f:%.4f:%.4f'%tuple(p))" $2); N=$(python -c "import numpy as np,sys; print(len(np.load(sys.argv[1])['V'])-1)" $1); g=${4:-1280}
python - $2 <<'P'
import numpy as np,sys
G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; M=np.load(sys.argv[1])["M"][-1][B.index("head")]; H=np.load("bas.npz"); np.savez("bas_poz.npz",V=(H["V"]@M[:3,:3].T+M[:3,3]).astype("f4"),F=H["F"])
P
"$B" -b --factory-startup -P ag.py -- $W/$1 $W/govde2.npz $W/govde2.npz $W/T 4 -.2 3 $N 2>&1 | grep -E "Error"
python uyarla.py B_din.npz T_$N.npz B_h.npy uT.npz uT_h.npy
BAS=$W/bas_poz.npz "$B" -b --factory-startup -P ciz.py -- $W/B_din.npz $W/uT.npz $W/uT_h.npy $W/$3 $K $g $((g*9/16)) 32 -.6 3 ${6:--.3} ${5:--.03} 2>&1 | grep -E "Traceback|Error:"
