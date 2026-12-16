import numpy as np
from lif import png
def renk(im,x,y):
    x=np.clip(x,0,im.shape[1]-2)
    y=np.clip(y,0,im.shape[0]-2)
    i=x.astype('i');j=y.astype('i')
    u=(x-i)[:,None];v=(y-j)[:,None]
    return (im[j,i]*(1-u)+im[j,i+1]*u)*(1-v)+(im[j+1,i]*(1-u)+im[j+1,i+1]*u)*v
def doku(boya,T,N):
    out=T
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

