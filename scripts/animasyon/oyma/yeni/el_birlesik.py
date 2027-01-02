"""el_birlesik.py : iki eli farklı biçimler: kd = sol kapalı + sağ düz. Tutuş yenilenince yeniden çalıştırılır."""
import numpy as np; A,B=np.load("y/el_kapali.npz"),np.load("y/el_duz.npz"); np.savez("y/el_kd.npz",iL=A["iL"],XL=A["XL"],iR=B["iR"],XR=B["XR"])
