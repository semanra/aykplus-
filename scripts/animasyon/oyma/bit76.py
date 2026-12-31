"""bit76.py bas.npz bit.npz : bitiş duruşu = başlangıcın aynası (yüzey dosyası 63-68'inki: t_bit)"""
import numpy as np,sys
mi=np.load("ayna.npy"); S=np.array([-1,1,1.],"f4"); K=np.load(sys.argv[1]); e=np.load("temel63/B_bas.npz"); b=np.load("temel63/B_bit.npz"); assert abs(e["P"][mi]*S-b["P"]).max()<1e-6; np.savez(sys.argv[2],P=K["P"][mi]*S,N=K["N"][mi]*S)
