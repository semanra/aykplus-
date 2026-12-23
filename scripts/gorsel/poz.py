"""v96: hareket görsellerindeki iki pozu ayırır ve üst üste hizalar -> src/app/47-poz.js içindeki EX_POSE tablosu.
Her görsel 1024x576; iki poz yan yana. g = aradaki boşluğun ortası, t1/t2 = pozların ortaya kayma miktarı (px, 1024 üzerinden).
Kullanım: python scripts/gorsel/poz.py   (yeni hareket görseli eklenince; Pillow + numpy ister)
Arada boşluğu olmayan görseller tabloya girmez, uygulamada sabit gösterilir."""
import re, glob, os
import numpy as np
from PIL import Image
out={}; bad=[]
W=1024
for f in sorted(glob.glob('img/hareket/*.webp'), key=lambda p:int(os.path.basename(p)[:-5]) if os.path.basename(p)[:-5].isdigit() else 0):
    n=os.path.basename(f)[:-5]
    a=np.asarray(Image.open(f).convert('RGBA'))[:,:,3]
    if a.shape!=(576,1024): bad.append((n,a.shape)); continue
    m=a>40
    cols=m.sum(0)
    # bosluk: 330..690 icinde en genis bos sutun araligi
    best=(0,0,0); s=None
    for x in range(330,695):
        if cols[x]==0 and x<694:
            if s is None: s=x
        elif s is not None:
            if x-s>best[0]: best=(x-s,s,x)
            s=None
    if best[0]<3: bad.append((n,'bosluk',best)); continue
    g=(best[1]+best[2])//2
    L=m[:,:g]; R=m[:,g:]
    if L.sum()<3000 or R.sum()<3000: bad.append((n,'kucuk')); continue
    lx=np.where(L.any(0))[0]; rx=np.where(R.any(0))[0]+g
    # hizalama: en cok ortusen kaydirma (4 px adim, 1/4 olcek)
    q=4
    LL=np.zeros((144,256),float); RR=np.zeros((144,256),float)
    ms=m[::q,::q].astype(float)
    LL[:,:g//q]=ms[:,:g//q]; RR[:,g//q:]=ms[:,g//q:]
    FL=np.fft.rfft(LL,512,axis=1); FR=np.fft.rfft(RR,512,axis=1)
    c=np.fft.irfft((np.conj(FL)*FR).sum(0),512)
    d=int(np.argmax(c)); d = d if d<256 else d-512
    ov=c[d]/min(LL.sum(),RR.sum())
    dx=d*q
    # ortak kutu: sol [lx0,lx1], sag kaydirilmis [rx0-dx, rx1-dx]
    x0=min(lx[0],rx[0]-dx); x1=max(lx[-1],rx[-1]-dx)
    cx=(x0+x1)/2; w=x1-x0
    t1=round(512-cx); t2=round(512-cx-dx)
    out[n]=(g,t1,t2,w,round(float(ov),2))
tab = ";".join(f"{k}:{v[0]},{v[1]},{v[2]}" for k, v in out.items())
p = "src/app/47-poz.js"
src = open(p, encoding="utf-8").read()
src = re.sub(r'const EX_POSE = "[^"]*";', lambda m: 'const EX_POSE = "' + tab + '";', src)
open(p, "w", encoding="utf-8", newline="\n").write(src)
print(len(out), "görsel tabloya yazıldı; sabit kalan:", bad)
