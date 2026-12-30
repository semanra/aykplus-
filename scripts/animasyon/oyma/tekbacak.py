"""python tekbacak.py : sol görünen bacağı (x<0) tek başına bırakır -> bacak.npz (iç yüzü görebilmek için); öbür yarı onun içine katlanır"""
import numpy as np
K=np.load("D_0.npz"); P,N=K["P"].copy(),K["N"].copy(); mi=np.load("ayna.npy"); s=P[:,0]>0; P[s]=P[mi[s]]-N[mi[s]]*.008; N[s]=N[mi[s]]; b=(P[:,2]<.6)&(~s); P[:,0]-=P[b,0].mean(); np.savez("bacak.npz",P=P,N=N); print("kayma",K["P"][b,0].mean())
