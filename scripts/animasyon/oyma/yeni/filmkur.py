"""filmkur.py KLASOR RENK CIKTI.mp4 FPS ad1 ad2 ... : kareleri ışıkla birleştirir, mp4 yazar (cv2)"""
from isik10 import *
def kare(k,a,r): return isik(*[np.array(Image.open(f"{k}/{p}{a}.png").convert("RGBA")) for p in("","m_")],r)
if __name__=="__main__":
    k,r,c,f=sys.argv[1:5]; L=sys.argv[5:]; G={a:kare(k,a,r) for a in dict.fromkeys(L)}; h,w=G[L[0]].shape[:2]; v=cv2.VideoWriter(c,cv2.VideoWriter_fourcc(*"avc1"),float(f),(w,h)); ok=v.isOpened()
    if not ok: v=cv2.VideoWriter(c,cv2.VideoWriter_fourcc(*"mp4v"),float(f),(w,h))
    [v.write(G[a][:,:,::-1]) for a in L]; v.release(); print("avc1" if ok else "mp4v",len(L),"kare",os.path.getsize(c))
