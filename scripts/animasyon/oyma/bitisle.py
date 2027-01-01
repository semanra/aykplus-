"""bitisle.py bas.npz orta.npz bas_basi orta_basi : N_bas, N_orta, N_bit (ayna) ve baş ağları B_bas, B_orta, B_bit"""
import numpy as np,sys,shutil
a,b,c,d=sys.argv[1:5]; shutil.copy(a,"N_bas.npz"); shutil.copy(b,"N_orta.npz"); shutil.copy(c,"B_bas.npz"); shutil.copy(d,"B_orta.npz"); shutil.copy("P0_ayakta.npz","N_ayakta.npz"); shutil.copy("bas_ayak4.npz","B_ayakta.npz")
mi=np.load("ayna.npy"); S=np.array([-1,1,1.],"f4"); K=np.load(a); np.savez("N_bit.npz",P=K["P"][mi]*S,N=K["N"][mi]*S); H=dict(np.load(c)); H["V"]=H["V"]*S; H["F"]=H["F"][:,::-1]; np.savez("B_bit.npz",**H)
