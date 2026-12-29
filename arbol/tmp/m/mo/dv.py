# dv.py: vuelos del Dundonald sobre la isla Disappointment real
from vuelos import *
D0=(12700,18500)
vuelo('d1',[(0,9800,20900,260,12700,18500,120),(1,10400,20600,240,12700,18400,130)],44,(60,14),dict(luz=1.8,nubes=.7,olas=1.7))
vuelo('d2',[(0,12300,18900,420,20500,17500,250),(1,12500,18800,400,20500,17500,250)],50,(300,12),dict(luz=1.8,nubes=.6))
vuelo('d3',[(0,12100,17000,60,13000,18500,130),(1,12200,17200,60,13000,18500,130)],58,(330,18),dict(luz=2.,nubes=.6,olas=1.7))
vuelo('d4',[(0,12700,24000,4200,12900,18400,0),(1,12700,23000,3600,12900,18400,0)],42,(300,30),dict(luz=2.,nubes=.3))
if __name__=='__main__':
    from multiprocessing import Pool
    def f(a):
        n,k,D=a; c,s,p,to=V[n](k,k*D); c=c.copy(); c[12:]=c[12:]/3; return tono(pinta(c,s,W=640,H=360,ss=2,**p),**{**TO,**to})
    A=[(n,k,5) for n in sys.argv[1].split(',') for k in (0.,.3,.65,1.)]
    with Pool(3) as p: r=p.map(f,A,1)
    cv2.imwrite('/tmp/m/p.jpg',(np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)])[...,::-1]*255).astype('u1'))
