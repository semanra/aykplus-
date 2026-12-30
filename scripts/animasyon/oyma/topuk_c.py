"""Ayaktaki yüzeyin dış topuk kesitini N boyunca düzelt. Ölçü birimi mm."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from bas_uretim import ramp
A=np.load('D_0.npz')
P,N=A['P'],A['N']
h=np.load('v_t_h.npy')
b=np.load('kutle_b.npy')
c=b.copy()
for s in [-1,1]:
    ix=np.flatnonzero((P[:,2]<.12)&(P[:,0]*s>.12)&(P[:,1]>-.055)&(np.load('B_din.npz')['P'][:,2]<.12))
    X=P[ix].astype(float)*1000+h[0,ix,None]*N[ix]
    x,y,z=X.T
    x=x*s
    nx,ny,nz=N[ix].T
    # Dış-arka yüzeyin tanjant düzlemindeki koordinatlar.
    a,beta=np.cos(.48),np.sin(.48)
    t=a*(y-36)-beta*(x-185)
    d=a*(x-185)+beta*(y-36)
    nd=a*s*nx+beta*ny
    use=(nd>.39)&(d>-24)
    def avg(q):
        u,v=np.rint(t+125).astype(int),np.rint(z+15).astype(int)
        g=np.zeros((250,180))
        np.add.at(g,(u[use],v[use]),np.broadcast_to(q,t.shape)[use])
        return map_coordinates(gaussian_filter(g,[8,8]),[t+125,z+15],order=1)
    # Yüzeydeki dar çukur ve kırıkları doldur, geniş yaydan küçük bir pay indir.
    mean=avg(d)/np.maximum(avg(1),1.e-8)
    mask=ramp((P[ix,2]*1000-8)/17)*ramp((112-P[ix,2]*1000)/31)
    mask*=ramp((nd-.47)/.38)*ramp((t+75)/36)*ramp((52-t)/29)*ramp((d+21)/11)
    # Tabanın üzerindeki yuvarlak kabarıklığı tüm dış yay boyunca al.
    # Kütleye kazınmış gölge çukurunu geçişin alt kenarına geri doldur.
    u,v,w=(P[ix].T*1000).astype(float)
    u*=s
    side=ramp((v+55)/44)*ramp((w-6)/21)*ramp((109-w)/34)
    side*=ramp((u-143)/35)*ramp((nx*s-.18)/.49)
    pad=(5.9-2.65*ramp((v-12)/49))*np.exp(-((w-48+4*ramp(v/51))/22)**2)
    trough=1.6*np.exp(-((w-29)/15)**2-((v-63)/17)**2)
    shift=side*(-h[0,ix]-pad)+trough*ramp((u-141)/22)*ramp((nx*s-.25)/.4)*ramp((w-9)/17)
    shift+=.42*(mean-d)*mask*(1-side)
    shift[abs(shift)<.001]=0
    c[ix]+=shift
    print(s,len(ix),np.count_nonzero(shift),shift.min(),shift.max())
assert np.array_equal(b[P[:,2]>=.12],c[P[:,2]>=.12])
np.save('kutle_c.npy',c)
h[0]+=c-b
np.save('kontrol/ayak_h.npy',h)
