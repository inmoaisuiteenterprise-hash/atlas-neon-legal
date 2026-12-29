import sys; from vuelos import *; from capa import grada,fin,u8,halo
from multiprocessing import Pool
def g(a):
    n,k,D=a.split(':'); k=float(k); c,s,p,to=V[n](k,k*float(D)); return cv2.resize(u8(fin(halo(grada(tono(pinta(c,s,W=1920,H=1080,ss=1,**p),**{**TO,**to}),.95,1.18,1.,som=(.0,.008,.018),tin=(1.03,1.,.95)),.7,30,.5))),(960,540),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    with Pool(4) as p: r=p.map(g,sys.argv[1:],1)
    cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)])[...,::-1])
