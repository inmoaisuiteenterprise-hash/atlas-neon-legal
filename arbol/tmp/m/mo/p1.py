from capa import *
import time
L=[]
def add(x): L.append(cv2.resize(u8(fin(x))[...,::-1],(960,540),interpolation=cv2.INTER_AREA))
t=time.time(); o=vista(carga('g005'),.5,.5,1.05,px=.03); a=duo(o.im)*luz(o,.5,.45,.7,.35); a=bruma(a,o,2.,.5); add(lluvia(a,2.)); print(time.time()-t)
t=time.time(); o=vista(carga('g005'),.5,.5,1.25,px=-.06,pz=.25); a=duo(o.im)*luz(o,.4,.45,.7,.35); a=bruma(a,o,4.,.5); add(lluvia(a,4.)); print(time.time()-t)
o=vista(carga('g017'),.5,.5,1.1,px=.04); add(chispas(bruma(duo(o.im)*luz(o,.6,.5,.6,.3,1.1,(1.15,.95,.7)),o,1,.4),1.,30))
o=vista(carga('g013'),.5,.5,1.1,px=.04); add(bruma(duo(o.im)*luz(o,.6,.5,.6,.3),o,1,.6))
o=vista(carga('f039'),.5,.5,1.1,px=.05); add(bruma(grada(o.im)*luz(o,.5,.4,.7,.35),o,1,.7))
o=vista(carga('f039'),.5,.5,1.2,px=-.05,pz=.3); add(bruma(grada(o.im)*luz(o,.5,.4,.7,.35),o,1,.7))
cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(L[i:i+2]) for i in (0,2,4)]))
