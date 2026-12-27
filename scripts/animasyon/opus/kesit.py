# yandan kesit çizimi: python kesit.py dosya.npz[:sıra] ... -> kk.png   (kalça-popo; renkler x=.05 .09 .13)
import numpy as np,cv2,sys
g=np.load("govde.npz",allow_pickle=True); F=g["faces"]; T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); S=2600; O=[]
for a in sys.argv[1:]:
    f,_,i=a.partition(":"); d=np.load(f); V0=d["V0"]; P=d["V"][int(i or -1)] if d["V"].ndim==3 else d["V"]; im=np.full((900,900,3),255,'u1'); yo=None
    for x0,c in((.05,(200,200,0)),(.09,(0,0,255)),(.13,(255,0,0))):
        q=[]
        for u,v in((0,1),(1,2),(2,0)):
            A,B=T[:,u],T[:,v]; xa,xb=V0[A,0],V0[B,0]; m=(xa-x0)*(xb-x0)<0; t=((x0-xa)/(xb-xa+1e-12))[m][:,None]; q.append(np.c_[P[A[m]]*(1-t)+P[B[m]]*t,V0[A[m]]*(1-t)+V0[B[m]]*t])
        q=np.vstack(q); q=q[(q[:,5]>.72)&(q[:,5]<1.22)]
        if yo is None: yo=(q[:,1].max()+.03,q[:,2].max()+.02)
        X=(900+(q[:,1]-yo[0])*S).astype(int); Y=((yo[1]-q[:,2])*S).astype(int)
        for h,w in zip(X,Y):
            if 0<=h<900 and 0<=w<900: cv2.circle(im,(h,w),2,c,-1)
        if x0==.09:
            ar=np.where(q[:,4]>-.0)[0]
            for z in np.arange(.80,1.20,.03):
                j=ar[np.argmin(abs(q[ar,5]-z))]; cv2.putText(im,f"{z:.2f}",(int(X[j])-70,int(Y[j])),0,.5,(0,0,0),1)
    O.append(im)
cv2.imwrite("kk.png",np.hstack(O))
