# nombre de la pizarra con caligrafía real (La Belle Aurore, OFL); conserva pizarra0 y los renglones borrados
import cv2,numpy as np
from texturas2 import mano,grano,sm
T='/tmp/m/tex/'; w,h=2200,1500; r=np.random.default_rng(2)
ras=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),1.2); ras/=ras.std()
j=mano('James',w,h,520,(540,400),'LaBelleAurore.ttf',5,.0,.03); j*=np.clip(.62+.55*ras*.6+.5*sm(.3,.6,grano(w,h,14,9)),0,1)*(.72+.45*sm(.3,.65,grano(w,h,5,44)))
j=np.clip(j,0,1); a=cv2.imread(T+'v1/pizarra0.jpg').astype('f4')/255
cv2.imwrite(T+'pizarra_j.png',(j*255).astype('u1')); cv2.imwrite(T+'pizarra.jpg',(np.clip(a+(j*.80)[...,None]*np.array([.8,.82,.8]),0,1)*255).astype('u1'),[1,95])
