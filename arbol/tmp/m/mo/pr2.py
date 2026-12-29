import sys,time,cv2,numpy as np; sys.path.insert(0,'/tmp/m/mo'); from isla import *
from multiprocessing import Pool
B=dict(cb=(.30,.35,.40),luz=1.5,amb=.42,ex=1.0,nubes=.75,olas=1.5)
T=[('norte',cam((34000,47000,1700),(21500,30000,150),44),sol(75,11),dict(niebla=.7,techo=240,bruma=1/22000)),
('ladera',cam((36500,29000,620),(23000,26500,300),38),sol(300,12),dict(niebla=1.2,techo=330,bruma=1/18000)),
('oeste',cam((9000,20000,420),(17000,10500,160),46),sol(300,8),dict(olas=2.2,cb=(.40,.36,.32),bruma=1/20000)),
('noche',cam((21000,52000,1900),(19000,36000,0),46),sol(80,30),dict(noche=.9,luz=.22,amb=.10,cb=(.14,.19,.27),fx=18855,fy=39010,fr=420,fi=2.4,niebla=.5,techo=200))]
def f(a):
    n,c,s,k=a; c[12:]=c[12:]/2; t=time.time(); return (tono(pinta(c,s,W=960,H=540,ss=2,**{**B,**k}),exp=.95,sat=.62,gam=1.35),round(time.time()-t,2))
if __name__=='__main__':
    with Pool(4) as p: r=p.map(f,T,1)
    print([x[1] for x in r]); o=[x[0] for x in r]; cv2.imwrite('/tmp/m/p.jpg',(np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[...,::-1]*255).astype('u1'))
