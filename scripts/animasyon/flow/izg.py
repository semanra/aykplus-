import cv2,numpy as np
K=np.load('k.npy',mmap_mode='r')
def izg(i,x0,y0,x1,y1,s,P=None):
    f=np.array(K[i])[y0:y1,x0:x1]; f=cv2.convertScaleAbs(f,alpha=1.5,beta=15); f=cv2.resize(f,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for x in range((x0+24)//25*25,x1,25): cv2.line(f,(int((x-x0)*s),0),(int((x-x0)*s),f.shape[0]),(0,170,220),1); cv2.putText(f,str(x),(int((x-x0)*s)+2,12),0,.4,(0,255,255),1)
    for y in range((y0+24)//25*25,y1,25): cv2.line(f,(0,int((y-y0)*s)),(f.shape[1],int((y-y0)*s)),(0,170,220),1); cv2.putText(f,str(y),(2,int((y-y0)*s)-3),0,.4,(0,255,255),1)
    cv2.putText(f,'kare %d'%i,(f.shape[1]-130,f.shape[0]-12),0,.8,(255,255,0),2); return f
if __name__=="__main__":
    cv2.imwrite('h1.png',np.hstack([izg(24,480,320,820,570,2.9),izg(32,480,320,820,570,2.9)]))
    cv2.imwrite('h2.png',np.hstack([izg(8,480,430,820,610,2.9),izg(16,480,420,820,600,2.9)]))
