import cv2,numpy as np
a=cv2.imread('/tmp/m/lib/016.jpg',0).astype(np.float32); h,w=a.shape
fo=cv2.resize(cv2.GaussianBlur(cv2.morphologyEx(cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.MORPH_CLOSE,np.ones((15,15))),(0,0),4),(w,h))
r=a/np.maximum(fo,1); K=3; b=cv2.resize(r,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(b,(0,0),2.4); t=np.clip((.80-b)/.16,0,1); t=t*t*(3-2*t); np.save('/tmp/m/mapa_tinta.npy',(t*255).astype(np.uint8)); print(t.shape)
c=t[3540:4800,3000:4920]; cv2.imwrite('/tmp/m/p.jpg',255-(c*230)); 
