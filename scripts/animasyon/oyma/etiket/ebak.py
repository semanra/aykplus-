from ortak_e import *; from tohum import KAS,T
import sys
L=np.load(sys.argv[1] if len(sys.argv)>1 else "etiket.npz")["no"]; R=np.zeros((34,3)); 
for k,_,_,h in KAS: R[k]=[int(h[i:i+2],16)/255 for i in(0,2,4)]
renk=R[L]; A=sys.argv[2] if len(sys.argv)>2 else "e"
def c(ad,l,**k):
    r=[izg_mm(a,renk=renk,olcek=1500,z=z,h=h,adim=50) for a,z,h in l]; hh=max(i.shape[0] for i in r); cv2.imwrite(f"{A}_{ad}.png",np.hstack([np.pad(i,((0,hh-i.shape[0]),(0,8),(0,0))) for i in r]))
U=(150,1130); c("bacak",[("on",U,(-10,200)),("ocap",U,(-20,180)),("dis",U,(-130,120)),("acap",U,(-210,30)),("arka",U,(-220,5)),("ic",U,(-120,140))])
T_=(1040,1640); c("govde",[("gon",T_,(-10,230)),("gocap",T_,(-30,200)),("gdis",T_,(-170,130)),("gacap",T_,(-230,70)),("garka",T_,(-250,5))]); B_=(1030,1570); c("kol",[("kon",B_,(160,430)),("kocap",B_,(70,290)),("kdis",B_,(-120,100)),("kacap",B_,(-320,-50)),("karka",B_,(-430,-160)),("kic",B_,(-100,110))])
