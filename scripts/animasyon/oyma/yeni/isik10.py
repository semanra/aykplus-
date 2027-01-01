"""isik10.py : isik9'un devamı. isik(resim, maske, renk, hale) : kas ışığı + uygulama çizimindeki gibi dışa taşan yumuşak hale. python isik10.py RENK CIKTI ad1 ad2 ... (r/AD.png + r/m_AD.png) [HALE ortamı]"""
import sys,os; sys.path.append("../isik90"); import numpy as np,cv2; from isik9 import isik as _i,RAMP,bl,sm; from PIL import Image
HEX={"mor":(.60,.33,1.),"turkuaz":(.12,.86,.79)}
def isik(im,ma,r,hale=.42):
    o=_i(im,ma,r).astype(float)/255;
    if r=='mor': mi=np.clip(ma[...,0]/255.,0,1)*(ma[...,3]/255.); gr=o.mean(2,keepdims=True); o=np.clip(gr+(o-gr)*(1+.38*sm(.15,.8,mi))[...,None],0,1)*(1-.04*sm(.15,.8,mi))[...,None]      # mor daha doygun
    m=np.clip(ma[...,0]/255.,0,1)*(ma[...,3]/255.); k=im.shape[1]/1000; A=im[...,3]/255.; c=np.array(HEX[r])
    g=(im[...,:3].astype(float)/255).mean(2)*A; b=bl(g,5*k); hac=np.clip((b-.47)/.30,-1,1)*sm(.1,.7,m)*(A>.5)      # hacim: aydınlık yüz açık, gölge yüz derin renkte
    o=np.where(hac[...,None]>0,1-(1-o)*(1-(.34 if r=='turkuaz' else .10)*hac[...,None]),o*(1+(.55 if r=='turkuaz' else .12)*hac[...,None]))
    h=.55*bl(m,9*k)+.45*bl(m,26*k); h=np.clip(h-.02,0,1)*hale; dis=1-sm(.05,.6,m); e=h*dis       # hale yalnız ışığın dışına; figürün yanmayan yerinde daha zayıf
    govde=sm(.5,1,A*0+(im[...,:3].mean(2)/255.>.16)); e=e*(1-.55*govde); return np.clip((1-(1-o)*(1-c*e[...,None]))*255,0,255).astype("u1")
def oku(ad): return np.array(Image.open(f"r/{ad}.png").convert("RGBA")),np.array(Image.open(f"r/m_{ad}.png").convert("RGBA"))
if __name__=="__main__":
    L=[Image.fromarray(isik(*oku(a),sys.argv[1],float(os.environ.get("HALE",.42)))) for a in sys.argv[3:]]; H=max(i.height for i in L); o=Image.new("RGB",(sum(i.width for i in L),H)); x=0
    for i in L: o.paste(i,(x,0)); x+=i.width
    o.save(sys.argv[2])
