# nabız gibi yanıp sönen video: python nabiz.py ÖNEK AÇI ÇIKTI.mp4 [mor] ; kareler ÖNEK_00_AÇI.png ... (0 ayakta, son = dip)
import cv2,numpy as np,sys,subprocess,glob,os
from multiprocessing import Pool
from isik import isik,kontur
on,ac,cik=sys.argv[1:4]; mor="mor" in sys.argv; FPS=30; esit='esit' in sys.argv; INIS,DIP,CIKIS,UST=(59,13,59,13) if esit else (39,8,39,20); NAB=4 if esit else 3;   # esit: iki ucu aynı olan hareket (90/90)
TOP=INIS+DIP+CIKIS+UST   # 106 kare = 3,5 sn, kareler zaten yumuşatılmış, iki nabız
son=max(int(f[len(on)+1:].split("_")[0]) for f in glob.glob(f"{on}_*_{ac}.png")); yum=lambda t:t
def yer(i):
    if i<INIS: return yum(i/INIS)
    i-=INIS
    if i<DIP: return 1.
    i-=DIP
    return 1-yum(i/CIKIS) if i<CIKIS else 0.
def kare(i):
    n=f"{on}_{round(yer(i)*son):02d}_{ac}"; p=(.14+.86*(.5+.5*np.cos(2*np.pi*NAB*(i-(65 if esit else 43))/TOP)))*(1 if esit else .38+.62*min(1,yer(i)*1.5)); im=cv2.imread(n+".png"); return isik(kontur(im,cv2.imread(n+"_d.png",-1)),cv2.imread(n+"_a.png",-1),p,mor)
if __name__=="__main__":
    ilk=cv2.imread(f"{on}_00_{ac}.png"); H,W=ilk.shape[:2]
    import imageio_ffmpeg; c=[imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","noise=alls=2:allf=t","-c:v","libx264","-crf","14","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",cik]
    with Pool(6) as h: K=h.map(kare,range(TOP),chunksize=4)
    p=subprocess.Popen(c,stdin=subprocess.PIPE); [p.stdin.write(k.tobytes()) for _ in range(3) for k in K]; p.stdin.close(); sys.exit(p.wait())
