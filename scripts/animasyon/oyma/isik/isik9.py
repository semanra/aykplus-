"""isik9.py : 2B ışık katmanı. isik(resim RGBA, maske RGBA, 'mor'|'turkuaz') -> RGB. Gri figürün kendisine dokunmaz; renk, figürün kendi aydınlığını izler, bu yüzden kas çizgileri ışığın içinden okunur."""
import numpy as np,cv2
RAMP={"mor":[(0,"07030f"),(.12,"1d0d3f"),(.28,"4a1f9a"),(.44,"7d3df0"),(.58,"a364ff"),(.76,"c79bff"),(1,"f3eaff")],"turkuaz":[(0,"00100f"),(.12,"03312f"),(.28,"066b64"),(.44,"0fb3a5"),(.58,"1fd1c1"),(.76,"7df0e4"),(1,"e6fffb")]}
def rampa(t,r,R=None): R=R or RAMP[r]; k=[a for a,_ in R]; c=np.array([[int(h[i:i+2],16) for i in(0,2,4)] for _,h in R],float)/255; return np.stack([np.interp(t,k,c[:,j]) for j in range(3)],-1)
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def isik(im,ma,r,bg=(12,14,13),R=None,kis=None,ort=.30,can=1.,ciz=1.25,ol=1.):      # R: başka renk merdiveni, kis: genel parlaklık, ort: zayıf ışıkta rengin örtmesi, can<1: zayıf ışığı canlandırır (isik10 KAD)
    im=im.astype(float)/255; A=im[...,3:]; f=im[...,:3]*A+np.array(bg)/255*(1-A); m=np.clip(ma[...,0].astype(float)/255,0,1)*(ma[...,3]/255.); g=f.mean(2)
    o=bl(g,2.2*ol); d=(g-o)*(1.25+(ciz-1.25)*sm(.02,.2,m))                                  # çizgiler biraz daha belirgin
    guc=m**(.9*can); k=kis or (.80 if r=='turkuaz' else 1.); t=g*(.62+.62*guc)*k+d+.05*guc; t=np.where(t>.62*k+.02,(.62*k+.02)+(t-.62*k-.02)*(.45 if r=='turkuaz' else 1),t); t=np.clip(t,0,.97)      # güçlü kas daha parlak basamakta
    w=np.clip(ort+(1-ort)*sm(.2,.95,m),0,1)*sm(.0,.14,m)*sm(.03,.13,g+.05)
    return np.clip((f*(1-w[...,None])+rampa(t,r,R)*w[...,None])*255,0,255).astype("u1")
def sm(a,b,t): q=np.clip((t-a)/(b-a),0,1); return q*q*(3-2*q)
