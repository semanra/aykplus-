from filmkur import *
R=[]
for a in("sc1","sc2","sc3"):
    f=[np.array(Image.open(f"y/asama/{p}{a}.png").convert("RGBA")) for p in("","m_")]; A=f[1][...,0]*(f[1][...,3]>0); yy,xx=np.where(A>40); cy,cx=int((yy.min()+yy.max())/2),int((xx.min()+xx.max())/2); r=int(max(np.ptp(yy),np.ptp(xx))/2+45)
    R.append(np.hstack([np.array(Image.fromarray(isik(*f,"turkuaz",kad=k)).crop((cx-r,cy-r,cx+r,cy+r)).resize((620,620),Image.LANCZOS)) for k in(0,3,4)]))
Image.fromarray(np.vstack(R)).save("g/parlak_yakin.png")
