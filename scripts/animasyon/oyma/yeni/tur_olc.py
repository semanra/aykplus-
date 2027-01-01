import sys,importlib.util as iu,numpy as np,cv2,json; from filmkur import *
def V(o): h=cv2.cvtColor(o,cv2.COLOR_RGB2HSV); m=(abs(h[...,0].astype(int)-87)<14)&(h[...,1]>90)&(h[...,2]>50); v=h[...,2][m]; s=h[...,1][m]; H=h[...,0][m]; t=np.percentile(v,95); return round(float(v[v>=t].mean())),round(float(np.median(v))),round(float(s[v>=t].mean())),round(float(H[v>=t].mean()*2))
if __name__=="__main__":
    y=lambda a,b:[np.array(Image.open(f"{b}/{p}{a}.png").convert("RGBA")) for p in("","m_")]
    # mor ve kademe 0 aynı mı: eski kodla karşılaştır
    import subprocess; 
    J=json.load(open("y/film_s/is.json"))["kareler"]; u=[j["u"] for j in J]; I=[0,int(np.argmin(abs(np.array(u)-.5))),54]; print("kareler",I,[u[i] for i in I])
    for i in I:
        a=y(f"{i:03d}","y/film_s"); print(i,{k:V(isik(*a,"turkuaz",kad=k)) for k in(0,1,2)}," (V en parlak %5, V orta, doygunluk, ton)")
