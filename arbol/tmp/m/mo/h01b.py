# «Humo visto»: a ras del mapa de 1866; la lámpara proyecta la tinta y la sombra se lee en español
import os; os.environ['SESGO']='.15'
from mesa import *
from mesa import _monta,_ruido,_fibras
import functools
@functools.lru_cache(1)
def tex():
    t=np.load('/tmp/m/mapa_tinta.npy',mmap_mode='r')[2500:5900,1900:5700]; t=np.rot90(t,-1).copy()  # se lee en horizontal
    t=t.astype(np.float32)/255; TY,TX=t.shape; r=np.random.default_rng(4); ru=lambda s,a:_ruido(r,TY,TX,s,a)
    ti=np.clip(t*(.90+ru(4,.07)),0,1); fib=_fibras(r,TY,TX,16000); h=ru(2.4,.20)+ru(6,.12)+ru(30,.26)+fib*.9-cv2.GaussianBlur(ti,(0,0),2.2)*5+ru(420,22)
    # doblez del pliego
    y=np.arange(TY,dtype=np.float32)[:,None]; h=h-14*np.exp(-np.abs(y-(TY-1-0)*.0-TY*.37)/26)
    al=(.86+ru(60,.016)+ru(3,.010)-fib*.05+ru(300,.02))*(1-cv2.GaussianBlur(ti,(0,0),1.)*.90); rgb=al[...,None]*np.array([1.,.905,.75],np.float32)
    return _monta(rgb,h,(-0,0,TX,TY),r,TY,TX)
def pos(): # coordenadas en la textura girada: (x',y')=(TYsrc-1-y, x)
    f=lambda X,Y:((5900-1-Y*3)*1.,(X*3-1900)*1.); return f(1282,1392),f(1330,1330)
@functools.lru_cache(1)
def sombra():
    im=Image.new('L',(1100,640)); d=ImageDraw.Draw(im); d.text((550,180),'HUMO',255,fuente(NEWS,250),'mm'); d.text((550,440),'VISTO',255,fuente(NEWS,250),'mm'); return np.asarray(im,np.float32)/255
(CX,CY),(TXx,TXy)=pos()
def cuadro(t,D):
    k=t/D; s=senda([(0,TXx+470,TXy-520,math.log(2300),24,-26),(.30,TXx+60,TXy-60,math.log(1500),31,-12),(.62,TXx-60,TXy+190,math.log(1720),41,-4),(1,TXx-90,TXy+215,math.log(1600),49,1)]); c=s(k); cb=s(min(1,k+1/30/D))
    g=senda([(0,-760,-420,330),(.35,-900,-820,330),(.60,-160,-1150,430),(1,130,-1080,500)])(k); LU,LV,LZ=TXx+g[0],TXy+g[1],g[2]
    q=e3(k,.40,.66); 
    def paso(I,U,V): # sombra proyectada: nace estirada y torcida, y al centrarse la lámpara queda legible bajo la tinta
        if q<=0: return I
        inc=(1-q)*1.9; es=1+(1-q)*1.3; x=(U-(TXx-350)-inc*(V-TXy))*1.16+550; y=(V-(TXy+375+(1-q)*170))/es*1.16+320; b=.8+(1-q)*16
        m=cv2.remap(cv2.GaussianBlur(sombra(),(0,0),b),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return I*(1-m*.86*min(1,q*1.6))
    return pinta(tex(),c,cb,[(LU,LV,LZ,1050,1.9)],ambiente=.75,paso=paso,coc_=24)
if __name__=='__main__':
    L=[cv2.resize(cuadro(t,6.1)[...,::-1],(960,540),interpolation=cv2.INTER_AREA)*255 for t in (.1,1.8,3.2,3.9,4.8,6.)]; cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(L[i:i+2]) for i in (0,2,4)]))
