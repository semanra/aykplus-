"""maskeler.py : video ve aşama maskeleri. m/s_i<u>.npy inerken, m/s_c<u>.npy çıkarken; m/o_<f>.npy. Güç: ayakta .45, yarım inişte .80, altta 1, yarım çıkışta .90"""
import numpy as np
INI=lambda u:.45+.55*u**.652; CIK=lambda u:.45+.55*u**.29 if u>0 else .45
if __name__=="__main__":
    import siddet as S
    b=S.squat(1.)
    for i in range(21): u=i/20; [np.save(f"m/s_{a}{u:.3f}.npy",(b*[g(u),1,1]).astype("f4")) for a,g in(("i",INI),("c",CIK))]
    for i in range(-16,17): f=i/16; np.save(f"m/o_{f:.3f}.npy",S.otur(f))
