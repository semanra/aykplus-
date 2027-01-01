"""cop.py cikti.png [(duruş, bar)...] : iskeletin çizgi resmi (yan, ön, üst) - duruşu hızlı denetlemek için"""
import numpy as np; from PIL import Image,ImageDraw; from kemikler import *
def cop(cik,L,bar=None,W=420,o=260):
    R=Image.new("RGB",(W*3,W*len(L)),(12,14,13)); g=ImageDraw.Draw(R)
    for r,(d,b) in enumerate(L):
        T=kur(d); ap=lambda a,p:T[a][0]@p+T[a][1]; gv=gov(T["_d"],np.stack([np.array([0,.03,z+dz]) for z in(1.03,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.84)]))
        for c,(h,v,sh) in enumerate(((1,2,1),(0,2,1),(0,1,-1))):
            q=lambda p:(c*W+W/2+p[h]*o,r*W+(W-25-p[2]*o*.78 if v==2 else W/2+50-p[1]*o*-1)); ln=lambda pts,col,w=3:g.line([q(p) for p in pts],fill=col,width=w)
            ln(list(gv),(220,220,220)); 
            for s,col in(("L",(90,200,255)),("R",(255,150,90))):
                H,Kn,A=ap("pelvis",HC[s]),ap("uyluk"+s,KC[s]),ap("kaval"+s,AN[s]); ln([gv[0],H,Kn,A,ap("ayak"+s,J("toe2-3."+s))],col); g.point(q(A)); ln([ap("gogus",SC[s]),ap("kus"+s,SH[s]),ap("ust"+s,EL[s]),ap("on"+s,WR[s]),ap("el"+s,J("finger3-1."+s))],col)
            if b is not None: ln([b-[.9,0,0],b+[.9,0,0]],(150,150,150),4); x,y=q(b); g.ellipse([x-5,y-5,x+5,y+5],outline=(200,200,200))
            if v==2: g.line([(c*W,r*W+W-25),(c*W+W,r*W+W-25)],fill=(70,70,70))
    R.save(cik)
if __name__=="__main__":
    from squat_d import squat; cop("g/cop_s.png",[squat(u)[:2] for u in(0,.5,1)])
