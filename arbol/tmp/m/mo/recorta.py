import cv2,numpy as np
G='043 047'.split(); L=[]
import os
for g in G:
    f='/tmp/m/gr/%s.jpg'%g
    if not os.path.exists(f): print('no',g); continue
    a=cv2.imread(f); h,w=a.shape[:2]; k=w/600; s=cv2.resize(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(600,int(h/k)),interpolation=cv2.INTER_AREA); q=cv2.blur((255-s).astype(np.float32),(15,15)); m=(cv2.morphologyEx(((255-s)>70).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))*255); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((23,23))); n,lb,st,_=cv2.connectedComponentsWithStats(m)
    m2=cv2.dilate(m,np.ones((25,25))); n,lb,st,_=cv2.connectedComponentsWithStats(m2); i=1+np.argmax(st[1:,4]); x,y,ww,hh=[v for v in st[i][:4]]; x+=16;y+=16;ww-=32;hh-=32; c=a[int(y*k):int((y+hh)*k),int(x*k):int((x+ww)*k)]
    if g in('025','033'): c=cv2.rotate(c,cv2.ROTATE_90_CLOCKWISE)
    cv2.imwrite('/tmp/m/gc/%s.jpg'%g,c,[1,95]); print(g,c.shape[:2],end=' ')
    k=min(380/c.shape[1],300/c.shape[0]); t=np.zeros((320,384,3),np.uint8); cc=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); t[:cc.shape[0],:cc.shape[1]]=cc; cv2.putText(t,g,(4,316),0,.6,(0,255,255),2); L.append(t)
while len(L)%6: L.append(np.zeros((320,384,3),np.uint8))
cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)]))
