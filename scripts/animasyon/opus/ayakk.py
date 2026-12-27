# ayak üstü kirişleri, tırnaklar, boğum çizgileri, alt bacak kirişleri ve kalçadaki açık lekenin eşitlenmesi.  python ayakk.py td.npy td_h.npy   (el.py'den sonra, maske.py'den önce)
import numpy as np,cv2,sys
g=np.load("govde.npz",allow_pickle=True); B=[str(b) for b in g["bones"]]; hd,tl=g["head"].astype(float),g["tail"].astype(float); W=g["W"]/g["W"].sum(1,keepdims=True); c0=g["co"].astype(float); vi=np.load("ince.npz")["V"][:len(c0)]
def h(b,uc=False):
    m=W[:,B.index(b+".L")]>.5; a,e=c0[m],vi[m]; ca,ce=a.mean(0),e.mean(0); u,_,vt=np.linalg.svd((a-ca).T@(e-ce)); R=vt.T@np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))])@u.T; r=R@((tl if uc else hd)[B.index(b+".L")]-ca)+ce; r[0]=abs(r[0]); return r
U=np.load("uvmap2.npz"); V=np.load("ince.npz")["V"]; T=4096; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); G=lambda x,s:np.exp(-(x/s)**2)
P=(V[U["v"]]*U["l"][...,None]).sum(1); P[:,0]=abs(P[:,0]); F=np.cross(V[U["v"][:,1]]-V[U["v"][:,0]],V[U["v"][:,2]]-V[U["v"][:,0]]); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-12
m=np.flatnonzero(P[:,2]<.42); p=P[m]; nz=F[m,2]; x,y,z=p.T
if __name__=="__main__" and "bak" in sys.argv:
    for i in range(1,6): print(i,h(f"toe{i}-1").round(3),h(f"toe{i}-{2 if i==1 else 3}",True).round(3))
    print("ayak",h("foot").round(3)); q=p[z<.05]; print(q.min(0).round(3),q.max(0).round(3)); sys.exit()
ton=np.zeros(len(m)); ust=ss(.10,.45,nz)
A=h("foot"); bas=np.array([A[0]-.004,A[1]-.050,0])   # kirişlerin toplandığı yer: bileğin önü
for i in range(1,6):
    k=h(f"toe{i}-1"); d=(k-bas)[:2]; L=np.hypot(*d); d/=L; r=p[:,:2]-bas[:2]; s=r@d/L; w=r@np.array([-d[1],d[0]]); w=w-.004*np.sin(np.pi*np.clip(s,0,1))*(i-2.5)*.6
    ag=ss(.02,.45,s)*ss(1.10,.86,s)*ust*(z<.13); c=1.25 if i==1 else 1.
    ton+=ag*c*(.070*G(w,.0026)-.062*(G(w-.0062,.0032)+G(w+.0062,.0032)))
    u=h(f"toe{i}-{2 if i==1 else 3}",True); e=(u-k); eL=np.linalg.norm(e); e/=eL; al=(p-k)@e; yak=np.linalg.norm((p-k)-np.outer(al,e),axis=1)<(.0145 if i==1 else .0100)
    for o_ in((.42,.50) if i==1 else(.30,.36,.62)): ton-=yak*ust*.085*G(al-o_*eL,.0011)
    # tırnak: açık oval, koyu ince kenar
    en=.0072 if i==1 else .0042; bo=.0085 if i==1 else .0050; yn=np.cross([0,0,1.],e); yn/=np.linalg.norm(yn); a_=al-(eL-(.0095 if i==1 else .0055)); b_=(p-k)@yn; q=np.sqrt((a_/bo)**2+(b_/en)**2); t_=yak*ss(.25,.55,nz)*(al>.35*eL); ton+=t_*(.055*ss(1.,.82,q)-.16*G(q-1.02,.14))
# alt bacak: kaval kirişi, yan kirişler ve Aşil kenarı – baldırdan bileğe kesintisiz
ac=np.arctan2(y-.018,x-.187); bo=ss(.10,.15,z)*ss(.40,.31,z); fr=lambda a,g_:G((ac-a+np.pi)%(2*np.pi)-np.pi,g_); eg=(z-.12)/.25
for a0,eg_,c in((-1.95,.35,1.),(-1.15,-.30,.9),(-.45,-.35,.8),(.55,-.10,1.),(2.55,.15,1.),(-2.85,.25,.7)): ton+=bo*c*(-.125*fr(a0+eg_*eg,.075)+.060*fr(a0+eg_*eg+.17,.09))
rg=np.random.default_rng(11); ton+=bo*.028*sum(np.sin(ac*f+o+z*e) for f,o,e in zip(rg.integers(26,70,7),rg.uniform(0,6.28,7),rg.uniform(-10,10,7)))/2.2
def har(a,s,k=m): q=np.zeros((T,T),'f'); c=q.copy(); q[U["y"][k],U["x"][k]]=a; c[U["y"][k],U["x"][k]]=1; b=lambda v:cv2.GaussianBlur(v,(0,0),s); return b(q)/(b(c)+1e-4)*(cv2.dilate(c,np.ones((7,7)))>0)
tn=har(ton.astype('f'),1.3); al=np.arange(len(P)); kal=har((ss(.0,.03,P[:,1])*ss(.80,.86,P[:,2])*ss(1.09,1.03,P[:,2])).astype('f'),4,al)
for f in sys.argv[1:]:
    E=np.load(f); L=E[...,0]+tn
    # kalça: kas içindeki açık/koyu yamalar eşitlenir, lifler kalır
    M=np.clip(np.maximum(E[...,1],0),0,1)*(kal>.02); M=cv2.erode(M,np.ones((9,9))); b=lambda v,s:cv2.GaussianBlur(v,(0,0),s); y_=b(L*M,16)/np.maximum(b(M,16),.02); g_=b(L*M,110)/np.maximum(b(M,110),.02); L=L-(y_-g_)*.80*b(M,9)*kal
    E[...,0]=np.clip(L,.10,.92); np.save(f,E)
print("ayakk",float(ton.min()),float(ton.max()))
