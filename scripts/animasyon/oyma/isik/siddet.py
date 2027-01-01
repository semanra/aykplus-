"""siddet.py ETIKET.npz : duruşlara göre kas ışığı şiddeti (köşe başına). Çıktı m/<ad>.npy (n,3): kırmızı = şiddet (0-1), yeşil = ana kas mı (1/0), mavi = figür.
Kenar yalnız içe doğru yumuşar; komşu kasa taşmaz."""
import numpy as np,sys,os; U="../oyma111/"; E=np.load(sys.argv[1]); no,yan=E["no"].astype(int),E["yan"].astype(int); D=np.load(U+"D_0_B.npz")["P"].astype(float); Q=np.load(U+"B_din.npz")["Q"]; n=len(D); os.makedirs("m",exist_ok=True)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); kom=np.r_[Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]; der=np.bincount(kom[:,0],minlength=n)+np.bincount(kom[:,1],minlength=n)
def yum(v,k):
    for _ in range(k): v=(np.bincount(kom[:,0],v[kom[:,1]],n)+np.bincount(kom[:,1],v[kom[:,0]],n))/der
    return v
ON={}   # kas -> içe yumuşak örtü
def ortu(k,s):
    if (k,s) not in ON: b=((no==k)&(yan==s)).astype(float); ON[k,s]=np.clip(2*yum(b,int(os.environ.get("YUM",28)))-1,0,1)**.8*b
    return ON[k,s]
L,R=1,-1; ark=sm(-.055,-.005,D[:,1])   # gluteus medius: yalnız arka lifler (dinlenmede y ekseni arkaya)
def kur(ad,ana,yar,hafif):
    S=np.zeros(n); A=np.zeros(n)
    for L_,anami in((ana,1),(yar,.5),(hafif,0)):
        for k,s,g,*m in L_: o=ortu(k,s)*(m[0] if m else 1); S=np.maximum(S,o*g); A=np.where(o>0,anami,A)
    np.save(f"m/{ad}.npy",np.stack([S,A,np.ones(n)],1).astype("f4")); print(ad,"yanan köşe",int((S>.05).sum()))
H=.26
def doksan(ad,on): kur(ad,[(18,on,1.),(19,on,.92,ark)],[],[(25,-on,H)])
doksan("bas",L); doksan("bit",R); kur("orta",[],[],[(18,L,.34),(18,R,.34),(19,L,.26,ark),(19,R,.26,ark)])
B=(L,R); sq=([(22,s,1.) for s in B]+[(23,s,1.) for s in B]+[(18,s,.95) for s in B],[(25,s,.58) for s in B]+[(21,s,.58) for s in B],[(k,s,.27) for k in(13,26,27,30) for s in B])
kur("squat",*sq); g=.55; kur("ayakta",*[[(k,s,v*g) for k,s,v in l] for l in sq]); kur("ayakta_tam",*sq)
