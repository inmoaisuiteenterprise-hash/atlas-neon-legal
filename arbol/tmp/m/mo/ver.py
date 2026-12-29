# ver.py nom luz=peso ... : mira una escena revelada
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/m/mo'); from capa import _aces
n=sys.argv[1]; s=sum(np.load(f'/tmp/m/m3/{n}_{a.split("=")[0]}.npy').astype('f4')*float(a.split('=')[1]) for a in sys.argv[2:]); im=_aces(np.clip(s,0,None),2.1); k=min(1,1500/im.shape[1]); cv2.imwrite('/tmp/w/v.jpg',cv2.resize((im[...,::-1]*255).astype('u1'),None,fx=k,fy=k,interpolation=3),[1,88]); print(im.shape,im.mean())
