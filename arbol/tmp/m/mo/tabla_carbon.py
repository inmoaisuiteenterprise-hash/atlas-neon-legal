# escritura a carbón de la tabla (Dawning of a New Day, OFL); respeta la veta de tabla_h
import cv2,numpy as np
from texturas2 import mano,grano,sm
T='/tmp/m/tex/'; ve=np.load(T+'v1/tabla_h.npy').astype('f4'); ve/=ve.std(); h,w=ve.shape
L=[('Minerva',250,(170,20)),('4 men 1 officer',150,(1660,90)),('Leith',175,(380,520)),('May 10th 1864',170,(1250,410)),('March 25th 1865',170,(1350,672))]
r=np.random.default_rng(3); g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),1.6); g/=g.std()
from PIL import ImageFont
def puntos(q,t,s,xy,inc): # la fuente no pone punto a la i: se añade a mano
    tam=int(s*1.62); f=ImageFont.truetype('/tmp/out/f/DawningofaNewDay.ttf',tam); x=xy[0]
    for p in t.split(' '):
        for k,c in enumerate(p):
            if c=='i': b=f.getbbox('i'); X=x+f.getlength(p[:k])+(b[0]+b[2])/2+tam*.05; Y=xy[1]+b[1]-tam*.10-(X-xy[0])*inc; cv2.ellipse(q,(int(X),int(Y)),(int(tam*.030),int(tam*.022)),-35,0,360,1.,-1,cv2.LINE_AA)
        x+=f.getlength(p)+tam*.34
    return q
for i,(t,s,xy) in enumerate(L):
    q=mano(t,w,h,int(s*1.62),xy,'DawningofaNewDay.ttf',20+i,.017,(.02,-.015,.03,.01,-.01)[i]); q=puntos(q.copy(),t,s,xy,(.02,-.015,.03,.01,-.01)[i]); q=cv2.GaussianBlur(q,(0,0),1.6)*np.clip(sm(-1.7,.2,ve+g*.5)*.55+.48,0,1)*(.74+.45*grano(w,h,7,30+i)); cv2.imwrite(T+f'carbon{i}.png',(np.clip(q,0,1)*255).astype('u1')); y,x=np.where(q>.2); print(t,x.min(),x.max(),y.min(),y.max(),'de',w,h)
