# jiron.py: pinta el jirón de nube simulado (jiron_sim.py). Dos simulaciones distintas, una detrás de otra, dan espesor
import numpy as np,cv2
from capa import W,H,sm
f32=np.float32; _j={}; PX,PY=80,360
def jiron(im,x,y,n,e=1.6,op=.95,luz=(.93,.91,.88),som=(.47,.49,.52)): # (x,y) = la roca en pantalla; e = píxeles de pantalla por celda; n = fotograma
    if not _j: _j.update({k:np.load('/tmp/m/rel/jiron%d.npy'%k,mmap_mode='r') for k in (0,1)})
    N=len(_j[0]); n=min(max(n,0),N-1.001); i=int(n); f=n-i; L=[]
    for k,(dx,dy,q) in enumerate(((0,0,1.),(-14,5,1.12))):
        a=_j[k][i].astype(f32)*(1-f)+_j[k][i+1].astype(f32)*f; M=np.float32([[e*q,0,x+dx-PX*e*q],[0,e*q,y+dy-PY*e*q]]); b=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC)/255; L.append((np.clip(b[...,0],0,1),np.clip(b[...,1],0,1)))
    (a0,l0),(a1,l1)=L; al=1-(1-a0*.80)*(1-a1*.80); l=(l0*a0+l1*a1*(1-a0*.8)*.92)/np.maximum(a0+a1*(1-a0*.8),1e-3); al=cv2.GaussianBlur(al,(0,0),1.6)*op; l=cv2.GaussianBlur(l,(0,0),2.)[...,None]; al=al[...,None]
    return im*(1-al)+(np.array(som,f32)*(1-l)+np.array(luz,f32)*l)*al
