"""yuz.py ve panel.py'nin 3. sürümünden yalnız şakak kesitini değiştirir."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from bas_uretim import skull, S, ramp

ring,z=skull()
A,B=[dict(np.load('bas_'+s+'3.npz')) for s in ('ayak','poz')]
a,b=A['V'].astype(float),B['V'].astype(float)
T=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0]
dist,ids=cKDTree(np.load('bas_ayak.npz')['V']).query((ring[:,np.arange(-17,18)]-[0,624.8,1554])*[1,1,-1]/S)
assert dist.max()<1e-6
w=a[ids[:,27],0]*S
# Dış destek sırasından iç basamağa kadar aynı öteleme.
hedef=CubicSpline([82,91,100,110,122,136,148,157,163],
                  [32,41.8,47.3,49.25,49.65,49.45,49.3,49.18,48.9])(z)
art=(hedef-w)*ramp((z-82)/14)*ramp((161-z)/9)
delta=np.zeros_like(a)
for s in (-1,1):
    j=ids[:,17+s*np.arange(18)]
    q=a[j]*S
    t=np.clip((q[:,13:18,1]-q[:,13:14,1])/np.maximum(q[:,17:,1]-q[:,13:14,1],.01),0,1)
    # Arkada kulağın hemen önündeki sabit sıraya bağlan.
    k=np.ones(j.shape)
    k[:,:9]=ramp(np.abs(q[:,:9,0])/w[:,None])
    k[:,13:]=1-t
    delta[j[:,:17],0]=s*art[:,None]*k[:,:17]/S
    # Panelin maske dibindeki tepe ve alt dönüşlerinde açık şerit kalmasın.
    for H in A,B:
        ton=H['TON']
        # En yakın panel testinin 94. sırada içeri taşıdığı tek koyu noktayı
        # ve üst uçta basamağın önüne geçen koyuluğu düzenle.
        kavis=(z>=76)&(z<97)
        for col,acik in ((9,1.04),(10,1.027)):
            ton[j[kavis,col]]=1+(acik-1)*ramp((z[kavis]-76)/19)
        for col in range(11,17):
            p=j[:,col]
            f=ramp((z-88)/9)*ramp((164-z)/10)
            ton[p]=np.minimum(ton[p],1-.48*f)
            ton[p[kavis]]=1-.48*ramp((z[kavis]-76)/18)
for name,D,v,d in [('ayak',A,a,delta),('poz',B,b,delta@T[:3])]:
    F=D['F']
    q=(v+d)[F]
    p=v[F]
    n=lambda x:np.cross(x[:,2]-x[:,0],x[:,3]-x[:,1])
    assert np.all((n(q)*n(p)).sum(1)>0)
    c=np.cross(np.roll(q,-1,1)-q,np.roll(q,1,1)-q)
    print(name,'concave',np.sum((c*n(q)[:,None]).sum(2)<=0),'mm',1000*abs(d).max())
    D['V']=(v+d).astype('f4')
    np.savez('bas_'+name+'4.npz',**D)
