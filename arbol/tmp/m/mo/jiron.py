# jiron.py: niebla prendida en la roca. Muchas capas de dos simulaciones (tamaños, tiempos y velos distintos) para que tenga cuerpo y no se lean los bucles de una sola
import numpy as np,cv2
from capa import W,H,sm
f32=np.float32; _j={}; PX,PY=80,360
#      sim  dx   dy   ex   ey  desfase ritmo opac desenf
CAPAS=((1,-150, 26, 3.0, 1.35, 95,.50,.66, 9.),(0, -60, 14, 2.6,1.45, 60,.55,.72, 6.),(1, 40,  4, 2.2,1.75,110,.60,.62, 5.),
       (0,-110, 34, 2.1, .95, 20,.62,.78, 4.),(1, -20, 22, 1.8,1.15, 45,.66,.74, 3.),(0, 60, 16, 1.6,1.35, 80,.70,.62, 2.4))
def jiron(im,x,y,n,e=1.,op=.95,luz=(.86,.85,.82),som=(.50,.52,.545)): # (x,y) = la roca en pantalla; n = fotograma
    if not _j: _j.update({k:np.load('/tmp/m/rel/jiron%d.npy'%k,mmap_mode='r') for k in (0,1)})
    N=len(_j[0]); T=np.ones((H//2,W//2),f32); S=np.zeros_like(T)
    for k,dx,dy,ex,ey,o,r,q,b in CAPAS:
        m=min(max(o+n*r,0),N-1.001); i=int(m); f=m-i; a=_j[k][i].astype(f32)*(1-f)+_j[k][i+1].astype(f32)*f
        ex_,ey_=ex*e*.5,ey*e*.5; M=np.float32([[ex_,0,(x+dx)/2-PX*ex_],[0,ey_,(y+dy)/2-PY*ey_]]); a=cv2.warpAffine(a,M,(W//2,H//2),flags=cv2.INTER_LINEAR)/255
        al=np.clip(cv2.GaussianBlur(a[...,0],(0,0),b*.7),0,1)*q; l=np.clip(cv2.GaussianBlur(a[...,1],(0,0),b),0,1); S+=T*al*l; T=T*(1-al)
    A=1-T; l=S/np.maximum(A,1e-3); A=cv2.resize(A,(W,H),interpolation=cv2.INTER_CUBIC); l=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; A=(np.clip(A,0,1)*op)[...,None]
    return im*(1-A)+(np.array(som,f32)*(1-l)+np.array(luz,f32)*l)*A
#       sim ex   ey  desfase ritmo opac desenf giro
COLUM=((1,1.50,1.70, 90,.75,.70,5.0,-3),(0,1.35,1.50, 50,.80,.75,4.0,-12),(1,1.15,1.25, 30,.90,.85,2.8,-7),(0,1.00,1.00,120,.85,.88,2.0,-10))
def columna(im,x,y,n,e=1.,ang=68.,op=.95,luz=(.90,.89,.87),som=(.42,.43,.45),sube=1.): # humo espeso de leña verde: las mismas capas, levantadas; sube = 0..1, cuánto ha crecido
    if not _j: _j.update({k:np.load('/tmp/m/rel/jiron%d.npy'%k,mmap_mode='r') for k in (0,1)})
    N=len(_j[0]); T=np.ones((H//2,W//2),f32); S=np.zeros_like(T); X=np.arange(640,dtype=f32)[None]; cor=(1-sm(.75,1.,(X-PX)/(560*max(sube,.02))))*sm(-14,6,X-PX)
    for k,ex,ey,o,r,q,b,g in COLUM:
        m=min(max(o+n*r,0),N-1.001); i=int(m); f=m-i; a=(_j[k][i].astype(f32)*(1-f)+_j[k][i+1].astype(f32)*f)/255; a=a*np.array([1,1],f32); a[...,0]*=cor
        t=np.radians(ang+g); u=np.array([np.cos(t),-np.sin(t)])*ex*e*.5; v=np.array([np.sin(t),np.cos(t)])*ey*e*.5; M=np.float32([[u[0],v[0],x/2-PX*u[0]-PY*v[0]],[u[1],v[1],y/2-PX*u[1]-PY*v[1]]])
        a=cv2.warpAffine(a,M,(W//2,H//2),flags=cv2.INTER_AREA if e<.8 else cv2.INTER_LINEAR); al=np.clip(cv2.GaussianBlur(a[...,0],(0,0),max(.5,b*.6*e)),0,1)*q; l=np.clip(cv2.GaussianBlur(a[...,1],(0,0),max(.6,b*e)),0,1); S+=T*al*l; T=T*(1-al)
    A=1-T; l=S/np.maximum(A,1e-3); A=cv2.resize(A,(W,H),interpolation=cv2.INTER_CUBIC); l=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; A=(np.clip(A,0,1)*op)[...,None]
    return im*(1-A)+(np.array(som,f32)*(1-l)+np.array(luz,f32)*l)*A
