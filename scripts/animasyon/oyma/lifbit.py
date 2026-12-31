"""lifbit.py : sağ kalçaya eklenen altı lifi (t3_bas->t4_bas, YD/YG kanalları) aynalayıp öbür yan yüzeyine (t4_bit) koyar"""
import numpy as np
mi=np.load("ayna.npy"); a,b,c=[dict(np.load(x+"_katman.npz")) for x in("t3_bas","t4_bas","t4_bit")]
for q in "012":
    d=((a["YD"+q]!=b["YD"+q])|(a["YG"+q]!=b["YG"+q]))[mi]
    assert np.all(c["YG"+q][d]==0),q
    for k in("YD"+q,"YG"+q): c[k][d]=b[k][mi][d]
    print(q,d.sum())
np.savez("t4_bit_katman.npz",**c)
