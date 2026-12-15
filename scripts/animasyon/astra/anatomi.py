"""Üç bakıştan poz yüzeyine, oradan UV teğet uzayına kabartma aktarımı (mm)."""
import numpy as np,sys
from silu_oturt import T,D,F,S,sm,ga,ip,Z,ref
from lif import png
out=D/'build/animasyon/sema'
N=int(sys.argv[1]) if len(sys.argv)>1 else 3072

from bolge import harita,ON,ARKA,YAN
on=harita(ON,'3x',590)
arka=harita(ARKA,'3x',1719)
yan=harita(YAN,'yan')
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
    f=renk(on,x*F+7.6*bacak,h)
    b=renk(arka,x*F+2.3*bacak,h)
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
    oran=sm(-.36,.36,t)
    ab=f+(b-f)*oran[:,None]
    # Yandaki elin uyluğa ve kolun gövdeye kopyalanmasını engelle.
    # Gizli kalça ve obliklerde kenar yerine komşu kas liflerinin tonu kullanılır.
    dis=sm(-.14,.46,nx)
    wt=1-sm(.31,.8,abs(t))
    izin=np.maximum(uzuv, np.maximum(sm(920,810,z),sm(1530,1590,z)))
    wt*=dis*izin
    # Elin örttüğü dış uyluğa, alttaki açık kuadriseps liflerini uzat.
    # Profilde parmak uçları 1318. satırda biter.
    sz=z-(1-uzuv)*np.maximum(0,z-700)*.61*sm(990,918,z)
    sy=renk(yan,300+y*S,49+(1854-sz)*S)

    alt=sm(870,802,z)
    wt*=.89
    M,K,L,C=((ab*(1-wt[:,None])+sy*wt[:,None])).T
    fade=sm(44,149,z)*sm(1680,1628,z)*(1-uzuv*sm(1070,1002,z))
    fade*=(1-.8*ga((z-553)/57)*sm(-55,0,y))
    fade*=(1-.78*ga((z-969)/88)*sm(-36,-125,y)*(1-uzuv))
    fade*=(1-.65*ga((z-1410)/67)*ga((x-173)/36))
    fade*=(1-.58*sm(.15,.85,-nx)*sm(1110,900,z))
    # orta form ve teğet normal için ayrı yükseklikler
    return np.stack(((M-.34)*fade,(4.6*K-1.38*M+.48*L)*fade, np.exp(-3.9*C*fade)),1)
def doku():
    v=np.load(T/'poz.npz')
    uv=v['tuv']*N-.5
    co=v['co']; tv=v['tv']
    tex=np.zeros((N,N,5),'f')
    acik=np.full((N,N),255,'uint8')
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
        det=boya(p)
        tex[yy[r],xx[r],:2]=det[:,:2]
        acik[yy[r],xx[r]]=np.uint8(255*det[:,2]) 
        tex[yy[r],xx[r],2:]=p[:,:3]
        dolu[yy[r],xx[r]]=True
    print('Pişirilen piksel',dolu.sum(),flush=True)

    # Eğik UV eksenlerini ortogonalleştir. UV adası dışına fark alma.
    normal=np.full((N,N,3),[128,128,255],'uint8')
    form=np.uint8(np.clip(128+206*tex[:,:,0],0,255))
    for r in range(1,N-1,96):
        i,j=np.where(dolu[r:min(N-1,r+96),1:-1]);i+=r;j+=1
        def fark(a,b):
            merkez=tex[i,j,1:]
            return ((tex[i+a,j+b,1:]-merkez)*dolu[i+a,j+b,None]
                   +(merkez-tex[i-a,j-b,1:])*dolu[i-a,j-b,None])
        u=fark(0,1);v=fark(1,0)
        def birim(q):
            return q/np.maximum(np.linalg.norm(q[:,1:],axis=1,keepdims=True),.16)
        u=birim(u)
        v=birim(v-u*(u[:,1:]*v[:,1:]).sum(1,keepdims=True))
        n=np.column_stack((-u[:,0],-v[:,0],np.ones(len(i),'f')))
        n[:,:2]=n[:,:2].clip(-.85,.85)
        normal[i,j]=np.uint8(128+127*n/np.linalg.norm(n,axis=1,keepdims=True))
    del tex
    tex=np.dstack((normal,form,acik))
    for _ in range(9):
        for axis,off in [(0,1),(1,-1),(0,-1),(1,1)]:
            i,j=np.where(~dolu & np.roll(dolu,off,axis))
            tex[i,j]=tex[(i-off*(axis==0))%N,(j-off*(axis==1))%N]
            dolu[i,j]=True

    png(out/'tx_normal.png',tex[:,:,:3])
    def yari(a):return np.uint8(a.reshape(N//2,2,N//2,2).mean((1,3))+.5)[:,:,None]
    png(out/'tx_form.png',yari(tex[:,:,3]))
    png(out/'tx_ufuk.png',yari(tex[:,:,4]))
if __name__=='__main__':doku()