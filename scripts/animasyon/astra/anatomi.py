"""Üç görünümden ortografik UV pişirme. R: ton, G: alçak frekanslı
kabartma, B: lif detayı. Işık ve malzeme Blender'da hesaplanır."""
import numpy as np,sys
from silu_oturt import T,D,F,S,sm,ga,ip,Z,ref
from lif import png
out=D/'build/animasyon/sema'
N=int(sys.argv[1]) if len(sys.argv)>1 else 4096
def blur(a,r):
    for axis in [0,1]:
        u=np.moveaxis(a,axis,0)
        u=np.pad(u,((r+1,r),(0,0)),mode='edge').cumsum(0)
        a=np.moveaxis((u[2*r+1:]-u[:-2*r-1])/(2*r+1),0,axis)
    return a
def bant(k):
    a=np.load(T/(k+'.npy'))
    b=blur(blur(a,3),3)
    c=blur(blur(a,11),8)
    return np.stack([a,b,c],2)
res=bant('3x')
yan=bant('yan')
o,a,s=ref()
def renk(im,x,y):
    x=np.clip(x,0,im.shape[1]-2)
    y=np.clip(y,0,im.shape[0]-2)
    i=x.astype('i');j=y.astype('i')
    u=(x-i)[:,None];v=(y-j)[:,None]
    return (im[j,i]*(1-u)+im[j,i+1]*u)*(1-v)+(im[j+1,i]*(1-u)+im[j+1,i+1]*u)*v
def boya(q):
    x,y,z,kol,nx,ny,nz=q.T
    nx*=np.sign(x)
    x=abs(x)
    # İki yarının hafif merkez kaymasını kas simetrisini bozmadan karşıla.
    bacak=sm(1060,380,z)
    h=54+(1854-z)*F
    f=renk(res,590+x*F+7.6*bacak,h)
    b=renk(res,1719+x*F+2.3*bacak,h)
    # Silindirik yan geçiş. Kol ve dizin gölge tarafı ön/arka kontura kilitlenmez.
    ant=np.interp(z,Z,s[2]);post=np.interp(z,Z,s[3])
    yf=np.interp(z,Z,s[0]);yb=np.interp(z,Z,s[1])
    # Çene altındaki boyun dokusunu kafa siluetine doğru sıçratma.
    yf=np.where(z>1615,np.interp(z,[1615,1655,1695],[-92,-91,-95]),yf)
    uzuv=sm(.19,.65,kol+.31*sm(166,215,x)*sm(1370,1490,z))
    mid=((1-uzuv)*(yf+yb)+uzuv*(ant+post))*.5
    cap=(1-uzuv)*(yb-yf)+uzuv*(post-ant)
    t=(y-mid)/np.maximum(16,cap*.5)
    t=.82*t+.18*ny
    oran=sm(-.23,.23,t)
    ab=f+(b-f)*oran[:,None]
    # Yandaki elin uyluğa ve kolun gövdeye kopyalanmasını engelle.
    # Gizli kalça ve obliklerde kenar yerine komşu kas liflerinin tonu kullanılır.
    dis=sm(-.14,.46,nx)
    wt=1-sm(.39,.84,abs(t))
    izin=np.maximum(uzuv, np.maximum(sm(920,810,z),sm(1530,1590,z)))
    wt*=dis*izin
    # Elin örttüğü dış uyluğa, alttaki açık kuadriseps liflerini uzat.
    # Profilde parmak uçları 1318. satırda biter.
    sz=z-(1-uzuv)*np.maximum(0,z-700)*.61*sm(990,918,z)
    sy=renk(yan,940+y*S,49+(1854-sz)*S)
    alpha=sm(.04,.44,abs(t))*(1-wt)
    alpha+=.33*(1-alpha-wt)*sm(.08,.36,ab[:,1])
    alfa=alpha[:,None]
    # Geçiş bölgesinde çizimdeki siyah fonu veya bir başka anatomik parçayı kullanma.
    I,L,G=(alfa*ab+wt[:,None]*sy+(1-alfa-wt[:,None])*.60).T
    hand=uzuv*sm(1030,981,z)
    fade=(1-hand*.79)*sm(20,87,z)*sm(1692,1648,z)
    fade*=1-sm(1590,1628,z)*sm(24,-65,y)*sm(68,38,x)
    # Kağıttaki geniş ışık lekelerinin etkisini sınırla. Oluklarda yerel kontrastı koru.
    oluk=sm(.48,.075,L)*sm(.55,.10,I)
    base=.59+fade*(.79*(L-.60)+.42*(L-G)+.38*(I-L)-.10*oluk)
    bump=.49+fade*(.79*(G-.58)+.39*(L-G)+.10*(I-L))
    detail=.5+fade*(I-L)*1.32
    return np.uint8(255*np.clip(np.stack((base,bump,detail),1),.015,1)+.5)
def doku():
    v=np.load(T/'poz.npz')
    uv=v['tuv']*N-.5
    co=v['co']; tv=v['tv']
    tex=np.zeros((N,N,3),'uint8')
    dolu=np.zeros((N,N),bool)
    # Vektörleştirilmiş üçgen tarayıcı
    bas=np.maximum(0,np.ceil(uv.min(1)).astype('i'))
    wh=np.maximum(0,np.minimum(N,np.floor(uv.max(1)).astype('i')+1)-bas)
    n=wh.prod(1)
    lim=n.cumsum()
    e=0
    while e<len(n):
        l=e
        e=min(len(n),np.searchsorted(lim,lim[l]+380000)+1)
        k=np.repeat(np.arange(l,e),n[l:e])
        s=np.arange(len(k))-np.repeat((lim-n)[l:e]-(lim[l]-n[l]),n[l:e])
        xx=bas[k,0]+s%wh[k,0]
        yy=bas[k,1]+s//wh[k,0]
        (ax,ay),(bx,by),(cx,cy)=uv[k].transpose(1,2,0)
        den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        with np.errstate(invalid='ignore',divide='ignore'):
            a=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den
            b=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den
        r=(a>=-1e-5)&(b>=-1e-5)&(a+b<=1.00001)
        u,w,t=co[tv[k[r]]].transpose(1,0,2)
        p=t+a[r,None]*(u-t)+b[r,None]*(w-t)
        tex[yy[r],xx[r]]=boya(p)
        dolu[yy[r],xx[r]]=True
    print('Pişirilen piksel',dolu.sum(),flush=True)
    for _ in range(9):
        for axis,off in [(0,1),(1,-1),(0,-1),(1,1)]:
            i,j=np.where(~dolu & np.roll(dolu,off,axis))
            tex[i,j]=tex[(i-off*(axis==0))%N,(j-off*(axis==1))%N]
            dolu[i,j]=True
    tex[~dolu]=(163,125,128)
    png(out/'tx_lif.png',tex)
    png(out/'tx_form.png',tex[:,:,1:2])
if __name__=='__main__':doku()
