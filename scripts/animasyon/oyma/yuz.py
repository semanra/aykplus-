"""38 başı. Ön yüzdeki dörtgen sıralarını maske ve basamağa dağıtır.
python yuz.py  -> bas_ayak2.npz, bas_poz2.npz
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from bas_uretim import skull, S, ramp

root=Path(__file__).resolve().parent
def build():
    A,B=[np.load(root/f'bas_{k}.npz') for k in ('ayak','poz')]
    a,b=A['V'].astype(float),B['V'].astype(float)
    F=A['F']
    assert np.array_equal(F,B['F'])
    T=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0]
    assert abs(np.c_[a,np.ones(len(a))]@T-b).max()<2e-7
    ring,r=skull()
    scale=np.array([1.,1.,-1.])/S
    origin=np.array([0,624.8,1554])
    dist,ids=cKDTree(a).query((ring[:,np.arange(-17,18)]-origin)*scale)
    assert dist.max()<1e-6
    # Kesitler: yükseklik, maske yarı eni, orta profilden kenara derinlik.
    keys=np.array([[76,26,18],[88,40,25],[97,45,27],[110,44.5,25],
       [128,43.2,21],[145,46,21],[157,49.3,22],[166,48.8,23],
       [178,40,23.5],[190,34.6,23],[208,30,18.5],[225,25.5,12.8],
       [235,22,9.4],[240,18,7.5],[245,13,6],[248,5,3]])
    W,D=CubicSpline(keys[:,0],keys[:,1:],axis=0)(r).T
    base=ring[:,:18].copy()
    target=base.copy()
    # Burun yalnızca sırtın iki yanında inceltilir, profil korunur.
    for i,z in enumerate(r):
        if not 76<=z<=247: continue
        w,d=W[i],D[i]
        f=base[i,0,1]
        tip=3.65*ramp((z-130)/41)*ramp((199-z)/27)
        chin=ramp((z-182)/49)
        x=w*np.array([0,.054,.117,.211,.33,.47,.625,.78,.925,.987,1.])
        u=x/w
        curve=(.47+.50*chin)*u*u+(.53-.50*chin)*(np.sqrt(u*u+.028)-np.sqrt(.028))/(np.sqrt(1.028)-np.sqrt(.028))
        forehead=ramp((156-z)/42)
        curve=curve*(1-forehead)+forehead*(.77*u*u+.23*u**4)
        curve=curve*(1-.7*chin)+.7*chin*u**3.2
        y=f+(d-tip)*curve+tip*(1-np.exp(-(x/4.5)**2))
        target[i,:11,:2]=np.c_[x,y]
        # 9-10 dış destek, 10-12 yaklaşık 2.6 mm basamak, 13 iç destek.
        edge=np.array([w,f+d])
        target[i,11:14,:2]=edge+np.array([[-.13,.39],[-.62,1.97],[-.60,2.5]])
        p=target[i,13,:2]
        end=base[i,17,:2]
        # Şakakta hafif çukur, çeneye doğru daha düz bir yanak düzlemi.
        # Arka sınırın tamamını tek bir sürekli kenar sırası izler.
        tmax=np.interp(z,[90,97,100,109,124,133,145,151,154,163,166,169,178,187,202,217,232,238,245],
                           [.03,.035,.26,.85,.965,.92,.55,.17,.04,.04,.21,.52,.90,.97,.965,.93,.67,.15,.07])
        for j,t in enumerate([tmax*.33,tmax*.67,tmax],14):
            hollow=2.3*np.exp(-((z-123)/25)**2)+.75*np.exp(-((z-182)/25)**2)
            target[i,j,:2]=p+(end-p)*t-[hollow*4*t*(1-t),0]
    # Yükseklik boyunca düzenli geçiş. Eski kafa kubbesi ve alt kapak sabit.
    weight=ramp((r-76)/18)*ramp((247-r)/7)
    v=base+(target-base)*weight[:,None,None]
    smooth=gaussian_filter1d(v[:,:,:2],1.45,axis=0)
    v[:,1:17,:2]+=weight[:,None,None]*(smooth[:,1:17]-v[:,1:17,:2])
    v[:,1:17,1]=np.maximum(v[:,1:17,1],base[:,0:1,1]+.02)
    # Yerel yüz tonu. Arka baş, kulak ve boyun eski malzemede kalır.
    ton=np.ones(len(a),'f4')
    panel=np.ones(len(a),'f4')
    delta=np.zeros_like(a)
    tag=np.zeros(len(a),bool)
    for sign in [-1,1]:
        ind=ids[:,17+sign*np.arange(17)]
        delta[ind]=(v[:,:17]-base[:,:17])*scale*[sign,1,1]
        x=v[:,:11,0]
        row=r[:,None]
        front=weight[:,None]*ramp((1.05-x/W[:,None])/.35)
        ton[ind[:,:11]]=1+front*(.10+.31*np.exp(-((row-115)/30)**2)
            +.15*np.exp(-((row-174)/7)**2-(x/5)**2)
            +.10*np.exp(-((row-236)/5)**2)
            -.30*np.exp(-((row-186)/4.4)**2-(x/7.8)**2))
        # Alt çene bitişi ve şakak kenarı. Panelin arka sınırında
        # rengi yumuşat, iç basamağı daha koyu bırak.
        ton[ind[:,:11]]*=1-.25*ramp((row-239)/4)*ramp((247-row)/3)
        fade=np.maximum(ramp((row-96)/10)*ramp((155-row)/11),
                        ramp((row-162)/10)*ramp((239-row)/10))
        panel[ind[:,11:17]]=(1.8+(np.array([.69,.72,.83,.96,1.18,1.65])-1.8)*fade)
        # İki panelin üst ve alt uçları daralır.
        for i,z in enumerate(r):
            if 97<=z<=154 or 163<=z<=238:
                tag[ids[i,17+sign*np.arange(11,17)]]=True
    mal=tag[F].all(axis=1).astype('u1')
    for name,U,O in [('ayak',a+delta,a),('poz',b+delta@T[:3],b)]:
        q=U[F]
        n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1])
        p=O[F]
        assert (n*np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1])).sum(1).min()>0
        c=np.cross(np.roll(q,-1,1)-q,np.roll(q,1,1)-q)
        print(name,len(U),len(F),'panel',mal.sum(),'concave',np.sum((c*n[:,None]).sum(2)<=0))
        np.savez(root/f'bas_{name}2.npz',V=U.astype('f4'),F=F,MAL=mal,TON=ton,PANEL=panel)

if __name__=='__main__':
    build()
