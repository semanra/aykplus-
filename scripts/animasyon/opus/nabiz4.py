# nabız gibi yanıp sönen video: python nabiz.py ÖNEK AÇI ÇIKTI.mp4 [mor] ; kareler ÖNEK_00_AÇI.png ... (0 ayakta, son = dip)
import cv2,numpy as np,sys,subprocess,glob,os
from multiprocessing import Pool
from isik import isik,kontur
on,ac,cik=sys.argv[1:4]; mor="mor" in sys.argv; FPS=30; dongu='dongu' in sys.argv; son=max(int(f[len(on)+1:].split("_")[0]) for f in glob.glob(f"{on}_*_{ac}.png"))
sm=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)))
if dongu:   # 90/90: kareler tam döngü; iki uçta 16 kare durur, ışık her uçta bir kez yavaşça yanar (≈3 sn)
    N=(son+1)//2; DUR=16; SIRA=[0]*DUR+list(range(1,N+1))+[N]*DUR+list(range(N+1,2*N)); NABIZ=[.5+.5*np.cos(2*np.pi*2*(k-DUR/2)/len(SIRA)) for k in range(len(SIRA))]; ETKI=[.74+.26*n for n in NABIZ]
else:       # squat: her kare tam bir kez gösterilir (tekrar eden kare takılma yapar); ayakta kas neredeyse sönük, çömeldikçe yanar, kalkarken söner (uygulamadaki resimler gibi)
    FPS=25 if son<60 else 50; DIP,UST=int(.40*FPS),int(.70*FPS); SIRA=list(range(son+1))+[son]*DIP+list(range(son-1,-1,-1))+[0]*UST; NABIZ=[sm(s/son*1.05) for s in SIRA]; ETKI=[.20+.80*n for n in NABIZ]
TOP=len(SIRA)
def kare(i):
    n=f"{on}_{int(round(SIRA[i])):02d}_{ac}"; im=cv2.imread(n+".png"); return isik(kontur(im,cv2.imread(n+"_d.png",-1)),cv2.imread(n+"_a.png",-1),NABIZ[i],mor,et=ETKI[i])
if __name__=="__main__":
    ilk=cv2.imread(f"{on}_00_{ac}.png"); H,W=ilk.shape[:2]
    import imageio_ffmpeg; c=[imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","noise=alls=2:allf=t","-c:v","libx264","-crf","14","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",cik]
    with Pool(3) as h: K=h.map(kare,range(TOP),chunksize=4)
    p=subprocess.Popen(c,stdin=subprocess.PIPE); [p.stdin.write(k.tobytes()) for _ in range(3) for k in K]; p.stdin.close(); sys.exit(p.wait())
