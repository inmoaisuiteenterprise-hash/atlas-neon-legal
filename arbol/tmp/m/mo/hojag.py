import cv2,glob,numpy as np,sys
fs=sorted(glob.glob(sys.argv[1])); n=int(sys.argv[3]); L=[]
for f in fs:
    a=cv2.imread(f); h,w=a.shape[:2]; k=min(300/w,400/h); b=np.zeros((400,300,3),np.uint8); c=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    for i in range(1,10): 
        cv2.line(c,(0,int(c.shape[0]*i/10)),(c.shape[1],int(c.shape[0]*i/10)),(0,0,255) if i==5 else (80,160,255),1); cv2.line(c,(int(c.shape[1]*i/10),0),(int(c.shape[1]*i/10),c.shape[0]),(0,0,255) if i==5 else (80,160,255),1)
    b[:c.shape[0],:c.shape[1]]=c; cv2.putText(b,f.split('/')[-1][:-4],(5,395),0,.7,(0,255,255),2); L.append(b)
while len(L)%n: L.append(np.zeros((400,300,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]))
