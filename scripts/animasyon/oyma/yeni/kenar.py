"""kenar.py : 55 karede, ışıktan uzak yerde (maskeden >~90 px) kademe 3 ve 4'ün 133'ten (kademe 0) farkı; ayrıca figürün bütün yarı saydam kenarında 133'ten parlak, turkuaz olmayan piksel"""
from filmkur import *; from concurrent.futures import ProcessPoolExecutor as PP
D=os.environ.get("KLASOR","y/film_s2"); OL=int(Image.open(D+"/000.png").width)/600
def bir(i):
    im,ma=[np.array(Image.open(f"{D}/{p}{i:03d}.png").convert("RGBA")) for p in("","m_")]; m=ma[...,0]/255*(ma[...,3]/255.); uz=cv2.distanceTransform((m<.02).astype("u1"),cv2.DIST_L2,5)>90*OL; e=(im[...,3]>3)&(im[...,3]<250); b=isik(im,ma,"turkuaz",kad=0,ol=OL).astype(int); r=[i]
    for k in(3,4):
        o=isik(im,ma,"turkuaz",kad=k,ol=OL).astype(int); d=o-b; r+=[int((abs(d).max(2)>8)[uz].sum()),int(abs(d)[uz].max()),int((e&(m<.02)&(d[...,0]>8)).sum())]
    return r
if __name__=="__main__":
    with PP(5) as h: R=np.array(list(h.map(bir,range(55))))
    for j,k in((1,3),(4,4)): print("kademe",k,"ışıktan uzakta farklı piksel: toplam",R[:,j].sum(),"en çok",R[:,j].max(),"(kare",R[R[:,j].argmax(),0],") en büyük fark",R[:,j+1].max(),"| kenarda gri parlak piksel: toplam",R[:,j+2].sum(),"en çok",R[:,j+2].max())
