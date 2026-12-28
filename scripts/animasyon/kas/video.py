# iniş kareleri -> ileri + geri döngü, kas parlaması derinlikle artar:  python video.py DEPO KLASÖR ÇIKTI.mp4
import sys,glob,subprocess,os,cv2,numpy as np,imageio_ffmpeg
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); depo,kl,cik=sys.argv[1:4]; sys.argv=["x",depo]
import birles
from birles import kare,isik
F=sorted(f[:-4] for f in glob.glob(kl+"/*.png") if not f.endswith("_a.png")); N=len(F); sm=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)))
K=[]
for i,f in enumerate(F):
    n=sm(i/(N-1)*1.05); a=kare(f,0.); 
    birles.isik=lambda im,m,p,n=n:isik(im,m,n,et=.25+.75*n); K.append(kare(f,n)); birles.isik=isik
S=[0]*15+list(range(N))+[N-1]*12+list(range(N-2,0,-1)); h,w=K[0].shape[:2]
p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","30","-i","-","-c:v","libx264","-crf","15","-pix_fmt","yuv420p","-movflags","+faststart",cik],stdin=subprocess.PIPE)
for _ in range(3):
    for i in S: p.stdin.write(K[i].tobytes())
p.stdin.close(); print("video",p.wait(),N,len(S)); cv2.imwrite(kl+"/../dizi.png",np.hstack([cv2.resize(K[i],None,fx=.5,fy=.5) for i in (0,N//3,N//2,2*N//3,N-1)]))
