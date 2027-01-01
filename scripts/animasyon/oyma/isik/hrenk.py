import numpy as np,sys; sys.path.insert(0,"../etiket"); import importlib.util as u
s=u.spec_from_file_location("tohum","../etiket/tohum.py"); t=u.module_from_spec(s); s.loader.exec_module(t); L=np.load("etiket.npz")["no"].astype(int)
no=np.zeros((len(L),3),"f4"); no[:,0]=L/40.; no[:,2]=1; np.save("m/hno.npy",no)
