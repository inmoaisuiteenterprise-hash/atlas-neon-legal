# espumar.py: palabras de espuma sobre el mar: encaje de burbujas que una ola junta y otra deshace, con la luz del propio oleaje
from util import *
import cv2,math,numpy as np
from PIL import Image,ImageDraw
_e={}
up=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC)
def _mask(txts,al,ancho): # 2 m por píxel; devuelve distancia con signo al borde de la letra, en metros, y su sitio
    k=(txts,al,ancho)
    if k not in _e:
        W_,H_=int(ancho/2)+240,int(al/2)+240; im=Image.new('L',(W_,H_)); d=ImageDraw.Draw(im); hl=(H_-240)/len(txts)
        for i,x in enumerate(txts):
            s=40
            while ft(ND,s+4).getlength(x)<(W_-240) and s*.72<hl*.74: s+=4
            d.text((W_/2,120+(i+.5)*hl),x,255,ft(ND,s),'mm')
        m=np.asarray(im)>127; _e[k]=((cv2.distanceTransform(m.astype('u1'),2,5)-cv2.distanceTransform((~m).astype('u1'),2,5))*2).astype(f32)
    return _e[k]
def _rui(sem,c): # ruido suave que se repite, 512
    k=(sem,c)
    if k not in _e: r=np.random.default_rng(sem).standard_normal((512,512)).astype(f32); r=np.tile(r,(3,3)); r=cv2.GaussianBlur(r,(0,0),c)[512:1024,512:1024]; _e[k]=r/r.std()
    return _e[k]
def _lee(T,u,v): return cv2.remap(T,(u%T.shape[1]).astype(f32),(v%T.shape[0]).astype(f32),1,borderMode=cv2.BORDER_WRAP)
def espuma(im,c,t,txts,cx,cy,al,ancho,t0,t1,t2,t3): # se lee mirando al oeste; nace t0–t1, se rompe t2–t3
    from cap11 import _encaje
    if t<=t0 or t>=t3: return im
    X=XX+.5-c[13]; Y=YY+.5-c[14]; v=[c[3+i]*X-c[6+i]*Y+c[9+i]*c[12] for i in range(3)]; q=np.where(v[2]<-1e-3,-c[2]/np.minimum(v[2],-1e-3),1e6); wx=np.clip(c[0]+v[0]*q,-1e5,1e5); wy=np.clip(c[1]+v[1]*q,-1e5,1e5)
    S=_mask(txts,al,ancho); h,w=S.shape; R=_rui(3,7); R2=_rui(5,2.2)
    a=(cy-wy); b=(wx-cx); n1=_lee(R,a/5+t*5,b/5+t*3); n2=_lee(R,a/5+200-t*4,b/5+90+t*4); f1=_lee(R2,a/3.2+t*3,b/3.2)
    s=cv2.remap(S,((a+n1*7)/2+w/2).astype(f32),((b+n2*7)/2+h/2).astype(f32),1,borderMode=cv2.BORDER_CONSTANT,borderValue=-400)
    p=(a/ancho+.5)+.05*n1+.03*f1 # avance de la ola que trae la espuma, de izquierda a derecha
    na=sm(0,.30,(t-t0)/(t1-t0)*1.45-p-.05); ro=sm(0,.55,(t-t2)/(t3-t2)*1.7-p*.9-.1+.10*n2)
    fr=np.exp(-(((t-t0)/(t1-t0)*1.45-p-.12)/.10)**2)*(1-sm(.9,1.2,p)) # cresta blanca que pasa
    E1,E2=_encaje(64,21),_encaje(32,22); l1=1-sm(.04,.30,_lee(E1,(a+n1*9)*.62+t*4,(b+n2*9)*.62+t*3)); l2=1-sm(.05,.42,_lee(E2,(a+n2*5)*1.1-t*5,(b+n1*5)*1.1)); en=np.maximum(l1,.75*l2)
    dn=sm(-7,9,s+4*f1) # cuerpo de la letra
    ca=sm(-75,-8,s+10*n1)*(1-dn)*.42 # encaje que se escapa alrededor
    viva=dn*np.clip(na+.45*fr,0,1)
    den=np.clip(1.12+.16*n1+.12*f1-1.5*ro,-.4,1.3) # 1 = espuma cerrada; al romperse queda el encaje y luego nada
    al_=viva*np.clip(sm(.25,1.,den)*(.80+.20*en)+en*sm(-.35,.35,den)*(1-sm(.25,1.,den)),0,1)+ca*en*na*(1-sm(.0,.8,ro))+.5*fr*en*sm(-160,-20,s)*(1-dn)
    al_=np.clip(cv2.GaussianBlur(al_.astype(f32),(0,0),.7),0,.96)
    L=im.mean(2).astype(f32); sB=up(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9)); on=cv2.GaussianBlur(L,(0,0),1.1)/(sB+.03); re=al_-cv2.warpAffine(al_,np.float32([[1,0,-1.5],[0,1,1.5]]),(W,H)) # grosor: canto con luz y canto con sombra
    lu=(.50+.55*np.clip(sB*1.5,0,.6))*np.clip(.62+.38*on,.55,1.5)*(1+.10*f1)*(1+.8*re); som=cv2.warpAffine(al_,np.float32([[1,0,-3],[0,1,4]]),(W,H)); im=im*(1-.35*np.clip(som-al_,0,1))[...,None]
    return im*(1-al_)[...,None]+(al_*lu)[...,None]*np.array([.93,.95,.93],f32)
