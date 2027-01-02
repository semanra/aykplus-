"""142 Alternating Curl: bir kol tamamen inmeden öbürü başlamaz; avuç yukarı döner, gövde sallanmaz."""
from poz import *
NO,AD=142,"08 Alternating Curl"; KAM=[14,4,5.3,.90]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=12; KASLAR=[{(a,k):v for a,v in {5:1.,6:1.,8:.55,9:.35}.items()} for k in(1,-1)]; IKI=True
def kol_(d,s,u):
    k=k_[s]; f=10+120*u; ust=1+6*gec(.6,1,u); on=sagital(f,.14*k*(1-u)+.10*k*u); q=rd(20+62*gec(0,.5,u)); ileri=np.array([0,-np.cos(rd(f)),np.sin(rd(f))]); bukul(d,s,sagital(ust,.19*k),on,np.cos(q)*ileri+np.sin(q)*np.array([k,0,0])); return tutamak(d,s)
def poz2(a,b): d=yeni(); dik(d); kusak(d,yukari=-1,geri=3); return d,{"dL":kol_(d,"L",a),"dR":kol_(d,"R",b)}
def poz(u): return poz2(u,u)
