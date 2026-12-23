import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
SRC=r"C:\Users\aykaraali\Desktop\AYK+ Egzersizler"
def bg_region(a):
    lum=a.mean(2); mn=a.min(2); ch=a.max(2)-mn
    white=(mn>=246)&(ch<8)
    lab,_=ndi.label(white)
    area=np.bincount(lab.ravel())
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    big=np.where(area>a.shape[0]*a.shape[1]*0.002)[0]
    seeds=set(border)|set(big); seeds.discard(0)
    seedmask=np.isin(lab,list(seeds))
    sc=a.shape[1]/1376.0
    gm=ndi.gaussian_gradient_magnitude(lum,sigma=max(1.0,sc))*sc
    soft=(lum>=150)&(gm<GRAD)
    lab2,_=ndi.label(soft)
    keep=np.unique(lab2[seedmask]); keep=keep[keep>0]
    reg=np.isin(lab2,keep)
    # gölgeler: yumuşak kenarlı açık gri alanlar (kenar eğimi düşük) arka plana katılır; makine/figür kenarı serttir
    lab3,_=ndi.label((lum>=SHADOW_LUM)&(ch<14)&(gm<SHADOW_SPLIT)); keep3=np.unique(lab3[seedmask]); keep3=keep3[keep3>0]
    extra=np.isin(lab3,keep3)&~reg
    lab4,k4=ndi.label(extra); objs=ndi.find_objects(lab4)
    for i in range(1,k4+1):
        sl=tuple(slice(max(0,s.start-4),s.stop+4) for s in objs[i-1])
        m=lab4[sl]==i
        edge=m&ndi.binary_dilation(reg[sl],iterations=3)
        if edge.sum()<5: continue
        if np.median(gm[sl][edge])<SHADOW_EDGE: reg[sl]|=m
    return ndi.binary_dilation(reg,iterations=2)
PILOT={19:os.path.join(os.path.dirname(os.path.abspath(__file__)),"19_duzeltilmis.png"),1:"Gemini_Generated_Image_sjgjhbsjgjhbsjgj.jpg",20:"Gemini_Generated_Image_xf6kyxf6kyxf6kyx.jpg",23:"Gemini_Generated_Image_bdsfpubdsfpubdsf.jpg",32:"Gemini_Generated_Image_v41gzov41gzov41g.jpg"}
HALO=0.35
GRAD=6.0
SHADOW_EDGE=22.0
SHADOW_LUM=130
SHADOW_SPLIT=18.0
ARROWS={3,21,36,66,67,104,85}
def src(n): return os.path.join(SRC, PILOT.get(n, f"{n}..jpg"))
# v98: makine çerçevesinin içindeki beyaz boşluklar (koyu temada beyaz kalmasın). Elle seçilmiş noktalar, kaynak görselin pikseli (x, y); figürün parlak yerleri listeye girmez.
HOLES={10:[(147,130),(839,130),(173,130),(864,129),(874,145),(186,145),(844,325),(151,333),(857,350),(166,356),(553,428)],
 3:[(188,178),(208,270),(194,269),(1121,286),(192,349),(208,332),(235,344),(354,520),(1000,520),(1001,623),(355,623)],
 11:[(815,79),(831,81),(790,322),(830,345),(524,369),(1151,370),(606,436),(1232,440)],
 36:[(613,112),(1227,111),(111,116),(725,118),(141,123),(754,124),(123,127),(131,126),(735,126),(743,126),(599,286),(588,147),(1204,147),(1214,146),(224,296),(589,325),(141,322),(754,323)],
 68:[(516,181),(1206,396),(527,399),(1108,399),(189,452),(782,454),(181,611),(1121,617)],
 76:[(413,605),(343,606),(931,601),(1000,606)],
 82:[(1022,607)],
 89:[(968,290),(797,584),(791,601)],
 91:[(450,386),(366,488),(999,488),(245,570),(880,571)],
 126:[(124,585),(757,585)],
 133:[(290,333),(446,332),(282,455),(455,453),(309,476),(433,482),(501,562),(228,524),(342,535),(386,536),(298,539),(230,565),(338,595),(264,627),(932,434),(912,472),(1015,596),(1047,596),(907,628)],
 145:[(607,91),(1226,91),(118,93),(737,92)],
 155:[(734,103),(749,292),(1209,172),(322,205),(409,206),(927,308),(1035,309),(779,382),(1178,382),(755,417),(1201,415),(1223,381),(734,381),(119,592),(609,592),(733,589),(1224,591)],
 168:[(1104,504),(471,527),(549,536)],
 170:[(215,574),(875,574),(142,586),(802,587)]}
# v98: zemindeki sert kenarlı açık gri gölge (koyu temada leke gibi durur). Değer: bu yükseklik oranının altındaki açık gri alanlar silinir.
FLOOR={68:.74,82:.80,91:.76,155:.84,170:.84}
KEEP={.80:[(985,588,1066,640)],.76:[(452,618,508,660),(1098,620,1156,660)]}   # çoğu bu kutuda kalan alan silinmez (arkadaki ayak da düz gri); anahtar FLOOR değeri
def process(path, erase=(), arrows=False, holes=(), floor=None):
    im=Image.open(path).convert("RGB")
    a=np.asarray(im).astype(np.float32)
    reg=bg_region(a)
    if floor:   # yalnız düz (desensiz) gri: ayak ve makine çizgili / gölgeli olduğu için seçilmez
        b=ndi.median_filter(a,size=(5,5,1)); lum=b.mean(2); low=np.arange(a.shape[0])[:,None]>=floor*a.shape[0]
        sd=np.sqrt(np.maximum(ndi.uniform_filter(lum**2,5)-ndi.uniform_filter(lum,5)**2,0))
        lab,k=ndi.label(low&(lum>=184)&(lum<=235)&(sd<3)&(b.max(2)-b.min(2)<12)&~reg)
        z=np.bincount(lab.ravel()); ic=np.zeros_like(z)
        for x0,y0,x1,y1 in KEEP.get(floor,()): ic+=np.bincount(lab[y0:y1,x0:x1].ravel(),minlength=len(z))
        big=np.where((z>=120)&(ic<z*.5))[0]; big=big[big>0]
        reg|=ndi.binary_dilation(np.isin(lab,big),iterations=6,mask=low&(a.mean(2)>=140))
        reg|=ndi.binary_dilation(reg&low,iterations=10,mask=low&(lum>=186)&(lum<=206)&(b.max(2)-b.min(2)<12)&(sd<9))
    if holes:
        lab,_=ndi.label((a.min(2)>=236)&(a.max(2)-a.min(2)<12)&~reg)
        for x,y in holes:
            if reg[y,x]: continue
            assert lab[y,x], f"boşluk noktası beyaz değil: {x},{y}"
            reg|=ndi.binary_dilation(lab==lab[y,x],iterations=2)
    for (x0,y0,x1,y1) in erase:  # fractional boxes: make pure white
        H,W=a.shape[:2]; a[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255; reg[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=True
    mn=a.min(2); ch=ndi.gaussian_filter(a.max(2)-mn,1.2)
    if arrows:
        sat=ch>30
        lab,k=ndi.label(ndi.binary_closing(sat,iterations=2))
        for i in range(1,k+1):
            m=lab==i
            if m.sum()<150: continue
            ring=ndi.binary_dilation(m,iterations=12)&~ndi.binary_dilation(m,iterations=5)
            frac=reg[ring].mean()
            if frac>0.85:
                print("  ok silindi", m.sum(), round(float(frac),2))
                mm=ndi.binary_dilation(m,iterations=5)
                a[mm]=255; ch[mm]=0; reg|=mm
        mn=a.min(2)
    ac2a=(255-mn)/255.0
    s=np.clip((ch-12)/40.0,0,1); s=s*s*(3-2*s)
    al=np.maximum(ac2a,s)
    al=np.where(reg,al,1.0)
    al=np.clip(al,0,1)
    safe=np.maximum(al,1e-3)[...,None]
    F=(a-255*(1-al[...,None]))/safe
    F=np.clip(F,0,255)
    al[al<0.02]=0
    # v: koyu zeminde ince koyu cizgiler (kablo) gorunsun diye hafif acik kenar
    if HALO:
        core=al>0.6
        sc=a.shape[1]/1376.0
        h=ndi.gaussian_filter(ndi.binary_dilation(core,iterations=max(1,round(2*sc))).astype(np.float32),1.0*sc)
        ha=np.clip(h,0,1)*HALO*(1-al)
        hc=np.array([225,225,230],np.float32)
        na=al+ha
        F=np.where(na[...,None]>0,(F*al[...,None]+hc*ha[...,None])/np.maximum(na,1e-3)[...,None],F)
        al=na
    rgba=np.dstack([F,al*255]).astype(np.uint8)
    return Image.fromarray(rgba,"RGBA")
def frame(img, W=1024, H=576, pad=0.05):
    bb=img.getchannel("A").point(lambda v:255 if v>8 else 0).getbbox()
    img=img.crop(bb)
    sw,sh=img.size; sc=min(W*(1-2*pad)/sw, H*(1-2*pad)/sh)
    img=img.resize((max(1,round(sw*sc)),max(1,round(sh*sc))),Image.LANCZOS)
    c=Image.new("RGBA",(W,H),(0,0,0,0)); c.paste(img,((W-img.width)//2,(H-img.height)//2),img)
    return c
if __name__=="__main__":
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for n in sys.argv[2:]:
        n=int(n); img=frame(process(src(n), arrows=n in ARROWS, holes=HOLES.get(n,()), floor=FLOOR.get(n)))
        p=os.path.join(out,f"{n}.webp"); img.save(p,"WEBP",quality=78,method=6)
        print(n, os.path.getsize(p)//1024,"KB")
