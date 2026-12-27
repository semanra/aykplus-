import numpy as np,cv2,sys
g=np.load("govde.npz",allow_pickle=True); B=[str(b) for b in g["bones"]]; W=g["W"]; F=g["faces"]
R=[]
for a in sys.argv[1:]:
    f,i=a.split(":"); d=np.load(f); P=d["V"][int(i)].astype(float); M=d["M"][int(i)]; hd=g["head"]; k=lambda b:M[B.index(b)][:3,:3]@hd[B.index(b)]+M[B.index(b)][:3,3]
    w,f3,f2,f5,e=k("wrist.L"),k("finger3-1.L"),k("finger2-1.L"),k("finger5-1.L"),k("lowerarm01.L"); D=f3-w; D[2]=0; D/=np.linalg.norm(D); Y=np.array([-D[1],D[0],0])
    im=np.full((620,1000,3),255,'u1'); mk=[j for j,b in enumerate(B) if b.endswith(".L") and b.startswith(("wrist","finger","metac","lowerarm"))]; s=W[:,mk].sum(1)>.5; kf=W[:,[j for j in mk if "finger1" in B[j]]].sum(1)>.4
    px=lambda q:(int(350+(q-w)@D*3000),int(520-q[2]*3000))
    for q in F:
        if not s[q].all(): continue
        y=(P[q]-w)@Y
        c=(0,0,220) if kf[q].any() else (200,200,200)
        for u in range(4): cv2.line(im,px(P[q[u]]),px(P[q[(u+1)%4]]),c,1,cv2.LINE_AA)
        for u,yy in((.0,1),):
            pts=[]
            for v in range(4):
                a1,b1=q[v],q[(v+1)%4]; y1,y2=y[v]-.0,y[(v+1)%4]-.0
                if y1*y2<0: pts.append(P[a1]+(P[b1]-P[a1])*(y1/(y1-y2)))
            if len(pts)==2: cv2.line(im,px(pts[0]),px(pts[1]),(0,0,0),3,cv2.LINE_AA)
    cv2.line(im,(0,520),(1000,520),(0,150,0),1); 
    for n in("wrist.L","finger3-1.L","finger3-2.L","finger1-1.L","finger1-2.L"): cv2.circle(im,px(k(n)),7,(255,0,0),-1)
    R.append(im)
cv2.imwrite("kk.png",np.hstack(R))
