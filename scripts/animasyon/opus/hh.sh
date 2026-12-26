bash gor.sh $1 "on:0:h:0:1.70:.46,c50:50:h:0:1.70:.46,yan:90:h:0:1.70:.46,arka:150:h:0:1.70:.46"; python -c "
import cv2,numpy as np
cv2.imwrite('$1.png',np.hstack([cv2.resize(cv2.imread(f'$1_{a}_g.png'),(512,768),interpolation=3) for a in('on','c50','yan','arka')]))"
