import cv2,numpy as np,sys,glob
L=[]
for n in sys.argv[1:]:
    s=0
    for f in glob.glob(f'/tmp/m/m3p/{n}_*.npy'):
        if not f.endswith('_z.npy'): s=s+np.load(f).astype(np.float32)*(.8 if 'frio' in f else 1)
    s=np.clip(s,0,None); x=np.clip((s*(2.51*s+.03))/(s*(2.43*s+.59)+.14),0,1)**(1/2.1); L.append((x[...,::-1]*255).astype('u1'))
if len(L)%2: L.append(L[0]*0)
cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]))
