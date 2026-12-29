"""python kutle.py durus_ince p.npz h.npy cikti_h.npy agirlik : büyük kas kütleleri (mm), 6 numaranın karesinde elle çizilen alanlardan"""
import numpy as np,cv2,sys
from scipy import ndimage as nd
K=np.load(sys.argv[1]); P=K["P"].astype(float); H=np.load(sys.argv[3]); w=np.load(sys.argv[5]); f,el,d,hz=np.load(sys.argv[2])["kam"]; c=np.array([0,-d*np.cos(el),hz+d*np.sin(el)]); fw=np.array([0,0,hz])-c; fw/=np.linalg.norm(fw); r=np.array([1.,0,0]); u=np.cross(r,fw); q=P-c; z=q@fw; O=2.; x=(640+f*(q@r)/z)*O; y=(360-f*(q@u)/z)*O
ayna=lambda p:[(1294-a,b) for a,b in p]
gog=[(640,238),(600,233),(577,250),(552,284),(556,300),(572,316),(600,328),(630,322),(643,310),(645,270)]; omz=[(574,232),(550,227),(525,240),(511,270),(514,306),(530,292),(556,262)]
kan=[(733,296),(741,310),(740,350),(732,390),(722,422),(715,408),(723,370),(727,330)]
AL=[(kan,6,5),(ayna(kan),6,5),(gog,13,15),(ayna(gog),13,15),(omz,6,12),(ayna(omz),6,12), # alan, mm, kenardan dolma (piksel)
 ([(548,488),(512,512),(490,538),(480,565),(505,572),(530,545),(556,505),(566,484)],5,9),([(565,500),(545,530),(522,565),(540,575),(560,545),(576,510)],4,7),
 ([(712,508),(748,514),(802,533),(842,562),(846,574),(806,566),(765,545),(725,522)],7,9),([(660,540),(690,546),(745,562),(775,575),(700,592),(668,585),(655,565)],6,9),
 ([(692,598),(720,585),(765,578),(800,581),(790,602),(745,612),(705,608)],8,8),([(500,600),(525,578),(552,575),(535,600),(505,626),(488,626)],5,7)]
EL=[(461,608,23,24,7),(842,592,22,22,5),(637,534,17,21,6)]
A=np.zeros((1440,2560),np.float32)
for p,mm,ta in AL: m=np.zeros(A.shape,np.uint8); cv2.fillPoly(m,[np.round(np.array(p)*O).astype(np.int32)],1); A+=mm*(1-np.exp(-nd.distance_transform_edt(m)/(ta*O))).astype(np.float32)
yy,xx=np.mgrid[:1440,:2560]
for a,b,sa,sb,mm in EL: A+=mm*np.clip(1-((xx/O-a)/sa)**2-((yy/O-b)/sb)**2,0,1)**.75
A=cv2.GaussianBlur(A,(0,0),3.2); np.save(sys.argv[4],np.stack([H[0]+nd.map_coordinates(A,[y,x],order=1,mode="nearest")*w,H[1]]).astype("f4"))
