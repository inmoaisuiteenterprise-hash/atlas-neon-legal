import sys,time,cv2,numpy as np; sys.path.insert(0,'/tmp/m/mo'); from isla import *
T=[('norte',cam((34000,47000,2300),(21500,30000,150),48),sol(55,14),{}),
('ladera',cam((36500,29000,900),(23000,26500,260),42),sol(60,16),dict(niebla=.5,techo=260)),
('oeste',cam((9000,20000,600),(20000,8500,120),50),sol(290,9),dict(olas=1.8,cb=(.55,.45,.36))),
('noche',cam((21000,52000,2600),(19000,36000,0),50),sol(80,24),dict(noche=.85,luz=.35,amb=.16,cb=(.20,.26,.36),fx=18855,fy=39010,fr=260,fi=2.))]
o=[]
for n,c,s,k in T:
    c[12:]=c[12:]/2; t=time.time(); a=tono(pinta(c,s,W=960,H=540,ss=2,**k)); print(n,round(time.time()-t,2)); o.append(a)
cv2.imwrite('/tmp/m/p.jpg',(np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[...,::-1]*255).astype('u1'))
