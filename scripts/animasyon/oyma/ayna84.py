"""ayna84.py bas.npz bit.npz [bas_basi bit_basi] : öbür yan = başlangıcın aynası (gövde; istenirse baş)"""
import numpy as np,sys
mi=np.load("ayna.npy"); S=np.array([-1,1,1.],"f4"); K=np.load(sys.argv[1]); np.savez(sys.argv[2],P=K["P"][mi]*S,N=K["N"][mi]*S)
if len(sys.argv)>3: a=np.load("z_bas_bas.npz")["V"]; b=np.load(sys.argv[3])["V"]; H=dict(np.load("z_bit_bas.npz")); H["V"]=(H["V"]+(b-a).mean(0)*S).astype("f4"); np.savez(sys.argv[4],**H)
