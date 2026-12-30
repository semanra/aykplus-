"""python ayrim.py d6.png cikti.png : yalnız bacaklarda kas ayrımı: keskin ton (6'nın kendi açık-koyusu), silik lif, kesintisiz ana sınır.
env LIFB (bacakta lif oranı), TONB (keskin ton gücü)"""
import cv2,numpy as np,sys,os
import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra
def yol(M,a,c,**k): # en ucuz yol (8 komşu), yalnız iki uç çevresindeki pencerede
    d=14; y0,x0=max(min(a[0],c[0])-d,0),max(min(a[1],c[1])-d,0); y1,x1=max(a[0],c[0])+d+1,max(a[1],c[1])+d+1; Q=M[y0:y1,x0:x1]; h,w=Q.shape; I=np.arange(h*w).reshape(h,w); r,q,v=[],[],[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        s1=(slice(0,h-dy),slice(max(-dx,0),w-max(dx,0))); s2=(slice(dy,h),slice(max(dx,0),w-max(-dx,0))); r.append(I[s1].ravel()); q.append(I[s2].ravel()); v.append((.5*(Q[s1]+Q[s2])*np.hypot(dy,dx)).ravel())
    G=sp.coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(q))),(h*w,h*w)).tocsr(); b=I[a[0]-y0,a[1]-x0]; e_=I[c[0]-y0,c[1]-x0]; _,pr=dijkstra(G,directed=False,indices=b,return_predecessors=True); z=[e_]
    while z[-1]!=b: z.append(pr[z[-1]])
    return [(i//w+y0,i%w+x0) for i in z[::-1]],0
e=lambda k,v:float(os.environ.get(k,v)); K=4; W,H=5120,2880; o=cv2.imread(sys.argv[1],-1).astype("f4")/65535
B=lambda a,s:cv2.GaussianBlur(a.astype("f4"),(0,0),s); im=cv2.cvtColor(cv2.imread("v6_0.png"),6).astype("f4")/255; m=(cv2.resize(cv2.imread("kare_mas.png",0),(1280,720))>127).astype("f4"); ort=lambda a,s:B(a*m,s)/np.maximum(B(m,s),1e-3)
bol=np.zeros((720,1280),"f4"); P=lambda p,v=1.:cv2.fillPoly(bol,[np.array(p)],v)
P([(548,468),(578,462),(600,512),(622,552),(655,552),(690,505),(704,470),(726,470),(730,505),(800,520),(842,560),(900,600),(900,700),(280,700),(280,540),(410,560),(470,560)])
bol=B(bol,5)
g=cv2.fastNlMeansDenoising((im*255).astype("uint8"),None,5,5,15).astype("f4")/255; g=.6*g+.4*im
L=np.maximum(ort(g,24),.16); t=np.clip((ort(g,.8)-ort(g,20))/L,-.55,.45)*np.clip(cv2.distanceTransform((m*255).astype("uint8"),2,5)/4-.3,0,1)
# bilek bantları ve diz kapağı: daha geniş ölçekte ton, lif ve çizgi yok
def leke(x,y,a,b_): X,Y=np.meshgrid(np.arange(1280),np.arange(720)); return np.exp(-(((X-x)/a)**2+((Y-y)/b_)**2)**2).astype("f4")
diz=np.maximum(leke(836,602,26,24),leke(456,617,24,22)); bant=leke(592,626,42,26); t*=1-.45*leke(384,566,16,18)
t_=np.clip((ort(g,1.2)-ort(g,34))/L,-.55,.45); t=t*(1-diz)+t_*1.5*diz; t=t*(1+e("BANT",.9)*bant)
ton=cv2.resize(B(t,.5),(W,H),interpolation=cv2.INTER_CUBIC); b=cv2.resize(bol,(W,H))
o[...,0]=o[...,0]*(1-b)+np.clip(.5+ton*e("TONB",.75),0,1)*b; dz=cv2.resize(diz,(W,H)); o[...,2]*=1-.8*dz; o[...,1]=.5+(o[...,1]-.5)*(1-b*(1-e("LIFB",.35)))
# ana sınırlar: iki uç arasında resmin en koyu vadisini izleyen kesintisiz yol
vad=np.clip((ort(g,3.5)-B(g,.7))/L,0,.3)/.3; mal=1/(.12+vad)
S=eval(open("sinir.txt",encoding="utf8").read()) if os.path.exists("sinir.txt") else []
ek=np.zeros((H,W),"f4")
def cek(q,r=3): # noktayı en yakın koyu vadiye çek
    x,y=q; w=vad[y-r:y+r+1,x-r:x+r+1]*np.exp(-(np.add.outer(np.arange(-r,r+1)**2,np.arange(-r,r+1)**2))/18); i=np.unravel_index(w.argmax(),w.shape); return x-r+i[1],y-r+i[0]
for noktalar,guc in S:
    yy=[]; noktalar=[cek(q) for q in noktalar]
    for a,c in zip(noktalar[:-1],noktalar[1:]): p,_=yol(mal,(a[1],a[0]),(c[1],c[0]),fully_connected=True,geometric=True); yy+=p if not yy else p[1:]
    y=np.array(yy,"f4"); q=np.pad(y,((6,6),(0,0)),"edge"); k=np.hanning(13); k/=k.sum(); y=np.stack([np.convolve(q[:,i],k,"valid") for i in(0,1)],1); n=len(y); al=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/14+.15,0,1)*guc
    tab=np.zeros((H,W),"f4")
    for i in range(n-1): cv2.line(tab,tuple(int(v*K*16+32) for v in y[i][::-1]),tuple(int(v*K*16+32) for v in y[i+1][::-1]),float(al[i]),int(e("KAL",4)),cv2.LINE_AA,4)
    ek=np.maximum(ek,tab)
ek=B(ek,1.6); r=o[...,2]*(1-b*(1-e("ESKI",.6))); o[...,2]=np.maximum(r,np.clip(ek*1.25,0,1)*b) if S else o[...,2]
cv2.imwrite(sys.argv[2],(np.clip(o,0,1)*65535).astype("uint16"))
v=cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA); cv2.imwrite('t4.png',cv2.resize(cv2.merge([im*.8,im*.8,np.maximum(im*.8,cv2.resize(ek,(1280,720),interpolation=cv2.INTER_AREA)*1.6)])[450:690,430:870]*255,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)); z=np.clip(.6*(1+1.8*(v[...,0]-.5))*(1+(v[...,1]-.5))*(1-.9*v[...,2]),0,1)*m
r=lambda a:cv2.resize(a[450:690,430:870],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); c=np.vstack([r(im),r(z)]); c=cv2.cvtColor((np.clip(c,0,1)*255).astype("uint8"),8)
for j in(0,720):
    for x in range(440,870,20): cv2.putText(c,str(x),((x-430)*3,j+12),0,.38,(0,255,255),1)
    for y in range(460,690,20): cv2.putText(c,str(y),(0,j+(y-450)*3+4),0,.38,(0,255,255),1)
cv2.imwrite("t3.png",c)
