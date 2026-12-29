import sys; from PIL import Image
a=Image.open("v6_0.png").convert("RGB"); i=Image.open(sys.argv[1]).convert("RGBA"); b=Image.new("RGB",i.size,(12,14,13)); b.paste(i,(0,0),i); s=i.width/1280
def k(box,out,W):
    x0,y0,x1,y1=box; h=int(W*(y1-y0)/(x1-x0)); o=Image.new("RGB",(2*W+10,h)); o.paste(a.crop(box).resize((W,h),Image.LANCZOS),(0,0)); o.paste(b.crop(tuple(int(q*s) for q in box)).resize((W,h),Image.LANCZOS),(W+10,0)); o.save(out)
k((490,180,800,430),"k1.png",900); k((780,480,950,620),"k2.png",800); k((440,440,870,670),"k3.png",1000); k((240,40,1040,720),"s1.png",800); k((250,480,560,660),"k4.png",900)
