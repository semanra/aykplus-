"""38 kütlesi, milimetre. python kutle_b.py [--onizle]
--onizle, ayrıca r/b_h.npy dosyasına v_son farkını uygular.
"""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import CubicSpline

root=Path(__file__).resolve().parent
def ramp(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u)
def bell(t):
    return np.exp(-t*t)
def abdomen(x,y,z,a):
    # Karın ön yüzünü 1 mm'lik yerel ızgaraya aktar. Derin çizgileri
    # büyütmemek için artışın bir kısmını geniş bir alana yay.
    ix=np.flatnonzero((abs(x)<103)&(y<-85)&(z>1015)&(z<1425))
    u,v=x[ix]+104,z[ix]-1014
    i,j=np.rint(u).astype(int),np.rint(v).astype(int)
    def smooth(q):
        grid=np.zeros((210,414))
        np.add.at(grid,(i,j),q)
        return map_coordinates(gaussian_filter(grid,[4.5,9]),[u,v],order=1)
    av=smooth(np.maximum(0,a[ix]))/np.maximum(smooth(1),1e-6)
    w=np.interp(z[ix],[1040,1130,1190,1270,1330,1370,1410],[47,66,77,85,81,71,60])
    mask=ramp((w-abs(x[ix]))/14)*ramp((z[ix]-1040)/70)*ramp((1410-z[ix])/32)*ramp((-y[ix]-87)/24)
    return ix,.20*mask*(.43*np.maximum(0,a[ix])+.57*av)
def heel(x,y,z,N):
    ix=np.flatnonzero((z<310)&(y>-70)&(abs(x)>55))
    X,Y,Z=abs(x[ix]),y[ix],z[ix]
    ny=N[ix,1]
    # Yan kenarları ve zemine oturan tabanı koru.
    # Aşil alt ucunu topukla tek kavis halinde birleştir.
    center=CubicSpline([0,30,55,75,100,130,160,200,260,310],
                       [141,132,123,118,115,112,112,115,117,117])(Z)
    d=X-center
    back=ramp((Y-12)/39)*ramp((Z-2)/24)*ramp((303-Z)/103)
    pad=7.7*bell(d/27)*bell((Z-44)/31)*ramp((81-Z)/24)
    tendon=4.6*bell(d/13)*ramp((Z-101)/32)
    hollow=-1.65*bell((abs(d)-20)/11)*bell((Z-155)/54)*ramp((Z-103)/20)
    return ix,back*ny*(pad+tendon+hollow)
def medial(x,y,z):
    # Oturuştaki sol iç uyluk. D_0 eşleşmesinde +X tarafıdır.
    ix=np.flatnonzero((x>0)&(x<150)&(z>550)&(z<990)&(y<55))
    X,Y,Z=x[ix],y[ix],z[ix]
    u=X+.19*(Z-797)
    upper=8.5*bell((u-52)/23)*bell((Y+84)/33)*bell((Z-792)/61)
    mid=6.6*bell((X-45+.12*(Z-699))/22)*bell((Y+43+.26*(699-Z))/32)*bell((Z-698)/65)
    mask=ramp(X/19)*ramp((150-X)/34)*ramp((Z-550)/66)*ramp((990-Z)/58)*ramp((55-Y)/38)
    return ix,(upper+mid)*mask
def build():
    a=np.load(root/'t38/kutle_a.npy')
    data=np.load(root/'D_0.npz')
    x,y,z=data['P'].T.astype(float)*1000
    b=a.copy()
    for func,arg in [(abdomen,(a,)),(heel,(data['N'],)),(medial,())]:
        ix,d=func(x,y,z,*arg)
        d[abs(d)<.0001]=0
        b[ix]+=d
        print(func.__name__,np.count_nonzero(d),np.round([d.min(),d.max()],3))
    assert np.isfinite(b).all()
    np.save(root/'kutle_b.npy',b)
    if '--onizle' in sys.argv:
        h=np.load(root/'v_son_h.npy')
        h[0]+=b-a
        (root/'r').mkdir(exist_ok=True)
        np.save(root/'r/b_h.npy',h)
if __name__=='__main__':
    build()
