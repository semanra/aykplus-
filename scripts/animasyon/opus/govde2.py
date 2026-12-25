import numpy as np,sys
hy,hz,hx,PO=[float(a) for a in sys.argv[1:5]]; cik=sys.argv[5]
D=dict(np.load("govde.npz",allow_pickle=True)); b=list(D["bones"]); V=D["co"].astype(float); hd=D["head"].copy(); tl=D["tail"].copy()
for s,sg in(("L",1),("R",-1)):
    h=np.array([sg*hx,hy,hz]); hd[b.index("upperleg01."+s)]=h; tl[b.index("pelvis."+s)]=h
# popo: geriye ve hafif aşağı dolgunluk, alt kıvrıma ve uyluk köküne yumuşak iniş
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
r=np.sqrt(((np.abs(V[:,0])-.082)/.085)**2+((V[:,2]-.955)/np.where(V[:,2]>.955,.125,.105))**2)
g=np.clip(1-r*.72,0,1); g=g*g*(3-2*g)*sm(-.02,.05,V[:,1])*sm(.0,.022,np.abs(V[:,0]))
print("etkilenen",(g>.02).sum(),"en çok cm",100*PO*g.max())
V[:,1]+=PO*g; V[:,2]-=PO*.22*g; V[:,0]+=np.sign(V[:,0])*PO*.12*g
DZ=float(sys.argv[6]) if len(sys.argv)>6 else 0
if DZ:
    for s_,sg in(("L",1),("R",-1)):
        m=(V[:,0]*sg>0)&(abs(V[:,2]-DZ)<.02); c=np.array([(V[m,0].min()+V[m,0].max())/2,V[m,1].min()+.56*np.ptp(V[m,1]),DZ]); print("diz",c.round(3),"önce",hd[b.index("lowerleg01."+s_)].round(3)); hd[b.index("lowerleg01."+s_)]=c; tl[b.index("upperleg02."+s_)]=c
D["co"]=V.astype('f'); D["head"]=hd; D["tail"]=tl; np.savez(cik,**D)
