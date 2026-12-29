import cv2,numpy as np,sys
n=sys.argv[1]; s=0
for a in sys.argv[2:]: g,k=a.split('='); s=s+np.load(f'/tmp/m/m3/{n}_{g}.npy').astype(np.float32)*float(k)
x=np.clip((s*(2.51*s+.03))/(s*(2.43*s+.59)+.14),0,1)**(1/2.1); cv2.imwrite('/tmp/m/p.jpg',(x[...,::-1]*255).astype(np.uint8))
