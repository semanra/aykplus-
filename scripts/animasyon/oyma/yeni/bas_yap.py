import numpy as np,sys
for a in sys.argv[1:]: H=dict(np.load("BA_ayakta.npz")); H["V"]=np.load(a)["bV"]; np.savez(a[:-4]+"_bas.npz",**H)   # kare dosyasından baş ağı
