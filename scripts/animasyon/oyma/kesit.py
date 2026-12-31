"""kesit.py cikti.png durus.npz [durus2...] : dizler yukarıda kasık; z ve x düzlemlerinde kesit; renk = dinlenmedeki yükseklik (mavi .78 = uyluk/kalça, kırmızı 1.08 = karın)"""
import numpy as np,sys,colorsys; from PIL import Image,ImageDraw
import siklastir as SK
D=np.load("D_0_B.npz")["P"]; f=SK.four(SK.grid[:,::2,::2]); fs=sys.argv[2:]; m=(D[f][:,:,2].min(1)>.70)&(D[f][:,:,2].max(1)<1.2)&(abs(D[f][:,:,0]).max(1)<.25); f=f[m]; z0=D[f][:,:,2].mean(1)
KES=[("z",a) for a in(.10,.12,.14)]+[("x",a) for a in(.025,.035,.045)]; W=420; S=W/16.
im=Image.new("RGB",((W+6)*len(KES),(W+6)*len(fs)),(70,70,70))
for r,fn in enumerate(fs):
    P=np.load(fn)["P"]; q=P[f]
    for c,(k,a) in enumerate(KES):
        i=2 if k=="z" else 0; h=q[:,:,i]-a; s=h>0; cr=s!=np.roll(s,-1,1); g=np.flatnonzero(cr.sum(1)==2); t=h/(h-np.roll(h,-1,1)+1e-12); pt=q+(np.roll(q,-1,1)-q)*t[:,:,None]; e=pt[g][cr[g]].reshape(-1,2,3)*100; o=[0,1] if k=="z" else [1,2]; e=e[:,:,o]
        kk=Image.new("RGB",(W,W),(18,18,18)); d=ImageDraw.Draw(kk); m0=np.array([0.,-19.] if k=="z" else [-17.,15.])
        for (u,v),zz in zip(e,z0[g]):
            b=[((w-m0)*S*[1,-1]+W/2) for w in(u,v)]
            if max(abs(b[0]-W/2))>W: continue
            tt=np.clip((zz-.78)/.30,0,1); d.line([tuple(b[0]),tuple(b[1])],fill=tuple(int(255*x) for x in colorsys.hsv_to_rgb(.66*(1-tt),.9,1)),width=2)
        d.text((8,6),f"{fn} {k}={a}",fill=(255,255,255)); im.paste(kk,(c*(W+6),r*(W+6)))
im.save(sys.argv[1])
