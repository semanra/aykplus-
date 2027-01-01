from ortak_e import *
def yan(ad,L): r=[izg_mm(*a) if not isinstance(a[-1],dict) else izg_mm(a[0],**a[1]) for a in L]; h=max(i.shape[0] for i in r); cv2.imwrite(f"iz_{ad}.png",np.hstack([np.pad(i,((0,h-i.shape[0]),(0,8),(0,0))) for i in r])); print(ad,[i.shape for i in r])
U=dict(z=(560,1120)); A=dict(z=(60,640))
if __name__=="__main__": yan("uyluk1",[("on",dict(h=(-20,230),**U)),("ocap",dict(h=(-20,230),**U)),("dis",dict(h=(-130,130),**U))])
if __name__=="__main__": yan("uyluk2",[("acap",dict(h=(-220,40),**U)),("arka",dict(h=(-240,10),**U)),("ic",dict(h=(-130,150),**U))])
if __name__=="__main__": yan("kaval1",[("on",dict(h=(40,220),**A)),("ocap",dict(h=(30,220),**A)),("dis",dict(h=(-90,110),**A))])
if __name__=="__main__": yan("kaval2",[("acap",dict(h=(-210,0),**A)),("arka",dict(h=(-220,-40),**A)),("ic",dict(h=(-110,90),**A))])
