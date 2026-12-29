import ctypes,math,numpy as np,cv2,os
from functools import lru_cache
D='/tmp/m/'; _l=ctypes.CDLL(D+'mo/libisla.so'); F=ctypes.POINTER(ctypes.c_float); U=ctypes.POINTER(ctypes.c_uint8)
class G(ctypes.Structure): _fields_=[('h',F),('c',U),('c2',U),('lt',U),('nz',F),('w',ctypes.c_int),('n',ctypes.c_int),('nw',ctypes.c_int),('cel',ctypes.c_float)]
fp=lambda a:a.ctypes.data_as(F); up=lambda a:a.ctypes.data_as(U) if a is not None else None
CEL=10.
@lru_cache(1)
def base():
    h=np.load(D+'sat/dem10.npy'); h=np.ascontiguousarray(np.where(h<0,0,h).astype(np.float32)); c=np.ascontiguousarray(cv2.imread(D+'sat/limpia.png')[...,::-1]); c2=np.ascontiguousarray(cv2.imread(D+'sat/invierno.png')[...,::-1])
    r=np.random.default_rng(3); n=1024; f=np.fft.fft2(r.normal(0,1,(n,n))); k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)); f*=np.exp(-(k/260.)**2)*(1-np.exp(-(k/90.)**2)); z=np.real(np.fft.ifft2(f)); z=(z/z.std()/2.2).astype(np.float32); return h,c,c2,np.ascontiguousarray(z)
def cam(o,mira,fov=50.,rol=0.,W=1920,H=1080):
    # x este, y sur, z arriba (metros desde la esquina noroeste)
    o,mira=np.array(o,float),np.array(mira,float); d=mira-o; d/=np.linalg.norm(d); de=np.cross([0,0,1.],d); de/=np.linalg.norm(de); ar=np.cross(d,de); ar=ar if ar[2]>0 else -ar
    c,s=math.cos(rol),math.sin(rol); de,ar=de*c+ar*s,ar*c-de*s; f=W/2/math.tan(math.radians(fov/2)); return np.array([*o,*de,*ar,*d,f,W/2,H/2],np.float32)
def sol(az,el): a,e=math.radians(az),math.radians(el); return np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)],np.float32)
DEF=dict(lejos=60000,t=0,bruma=1/38000,techo=160,niebla=0,amb=.55,luz=2.1,olas=1.,espuma=1.,otono=0,ex=1.25,noche=0,alt_l=0,bri_l=1,nubes=.35,hn=0,modo=0,fx=0,fy=0,fr=0,fi=0,corte=-1,det=1.,gb=0,cb=(.42,.47,.52),fc=1)
def pinta(c,s,letras=None,W=1920,H=1080,ss=2,prof=False,**k):
    p={**DEF,**k}; h,co,c2,nz=base(); P=np.array([p['lejos'],p['t'],p['bruma'],p['techo'],p['niebla'],p['amb'],p['luz'],p['olas'],p['espuma'],p['otono'],p['ex'],p['noche'],p['alt_l'],p['bri_l'],p['nubes'],p['hn'],p['modo'],p['fx'],p['fy'],p['fr'],p['fi'],p['corte'],p['det'],p['gb'],*p['cb'],p['fc']],np.float32)
    g=G(fp(h),up(co),up(c2),up(letras),fp(nz),h.shape[1],h.shape[0],nz.shape[0],CEL); o=np.empty((H,W,3),np.float32); d=np.empty((H,W),np.float32) if prof else None
    _l.isla(ctypes.byref(g),fp(c),fp(s),fp(P),ctypes.c_float(float(h.max())*p['ex']+max(0,p['alt_l'])+2),W,H,0,H,ss,fp(o),fp(d) if prof else None); return (o,d) if prof else o
def tono(o,exp=1.25,sat=.92,tinte=(1.,1.,1.),gam=1.55):
    o=np.maximum(o*exp,0); x=np.clip((o*(2.51*o+.03))/(o*(2.43*o+.59)+.14),0,1); g=x@np.array([.3,.59,.11],np.float32); x=g[...,None]+(x-g[...,None])*sat; return np.clip(x*np.array(tinte,np.float32),0,1)**(1/gam)
