"""grup.py N NO NO.. : N. grubun tek resmi. Her satır bir hareket: uygulamanın çizimi | başlangıç koyu | bitiş koyu | bitiş açık"""
import sys,glob,os,importlib; sys.path[:0]=["h"]; from PIL import Image,ImageDraw,ImageFont; N=sys.argv[1]; L=sys.argv[2:]; T="../../AYK+ Hareket videoları (deneme)/30 hareket/"; HI=560; F=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",26); R=[]
APP=os.environ.get("APP","../../Project AYK+/AYK-Plus-v12-yedek/img/hareket")
def sig(im,w,h,zem): r=min(w/im.width,h/im.height); i=im.resize((round(im.width*r),round(im.height*r)),3); s=Image.new("RGB",(w,h),zem); s.paste(i,((w-i.width)//2,(h-i.height)//2)); return s
for n in L:
    H=importlib.import_module("h"+n); d=f"y/h/{n}/f"; K=sorted(glob.glob(f"{d}/v_koyu/f_*.png")); A=sorted(glob.glob(f"{d}/v_acik/f_*.png")); import json; J=json.load(open(f"{d}/is.json")); q=[]; [q.extend([s[0]]*s[2]) for s in J["sira"]]; son=max(range(len(q)),key=lambda i:(float([k["u"] for k in J["kareler"] if k["ad"]==q[i]][0]),-i)); c=Image.open(f"{APP}/{n}.webp").convert("RGBA"); z=Image.new("RGB",c.size,(38,38,42)); z.paste(c,(0,0),c)
    s=Image.new("RGB",(900+3*600,HI+44),(18,18,20)); s.paste(sig(z,900,HI,(38,38,42)),(0,44)); [s.paste(sig(Image.open(p).convert("RGB"),600,HI,g),(900+600*i,44)) for i,(p,g) in enumerate(((K[2],(20,20,22)),(K[min(son+2,len(K)-1)],(20,20,22)),(A[min(son+2,len(A)-1)],(232,232,236))))]; D=ImageDraw.Draw(s); [D.text((x,5),t,font=F,fill=(235,235,235)) for x,t in((12,f"{H.AD} (no {n}) · uygulamadaki çizim"),(912,"film: başlangıç"),(1512,"film: öbür uç"),(2112,"açık zeminde"))]; R.append(s)
S=Image.new("RGB",(R[0].width,sum(r.height+10 for r in R)),(0,0,0)); y=0
for r in R: S.paste(r,(0,y)); y+=r.height+10
p=f"{T}GRUP {N} baş ve son kareler.png"; S.save(p); S.resize((S.width//2,S.height//2),3).save(f"g/grup{N}.png"); print(p,S.size)
