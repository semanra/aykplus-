import sys,subprocess,imageio_ffmpeg,os
from PIL import Image,ImageDraw,ImageFont
D,adim=sys.argv[1],int(sys.argv[2]); ff=imageio_ffmpeg.get_ffmpeg_exe(); W,H=334,724; os.makedirs(D,exist_ok=True)
for l in("tr","en"):
    src=f"build/magaza/v6/film/akis-{l}.mp4"; raw=subprocess.run([ff,"-loglevel","error","-i",src,"-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; n=len(raw)//(W*H*3); print(l,n,"kare",os.path.getsize(src)//1024,"KB")
    idx=list(range(0,n,adim)); f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",22)
    for s in range(0,len(idx),18):
        t=Image.new("RGB",(9*(W+8),2*(H+40)),"#777"); d=ImageDraw.Draw(t)
        for k,i in enumerate(idx[s:s+18]): x,y=k%9*(W+8),k//9*(H+40); d.text((x+6,y+6),f"{i/30:.1f} s",font=f,fill="white"); t.paste(Image.frombytes("RGB",(W,H),raw[i*W*H*3:(i+1)*W*H*3]),(x,y+36))
        t.save(f"{D}/film-{l}-{s//18+1}.png")
