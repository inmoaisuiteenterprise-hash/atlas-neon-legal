import ctypes,math,numpy as np,cv2,os,time
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
D='/tmp/m/'; _l=ctypes.CDLL(os.environ.get('ISLA',D+'mo/libisla3.so')); _c=ctypes.CDLL(D+'mo/libcielo.so'); F=ctypes.POINTER(ctypes.c_float); U=ctypes.POINTER(ctypes.c_uint8); I=ctypes.c_int
class G(ctypes.Structure): _fields_=[('h',F),('c',U),('c2',U),('lt',U),('nz',F),('mat',U),('dt',F*3),('ci',F),('mr',F*2),('w',I),('n',I),('nw',I),('W5',I),('N5',I),('cw',I),('ch',I),('cel',ctypes.c_float),('x5',ctypes.c_float),('y5',ctypes.c_float)]
fp=lambda a:a.ctypes.data_as(F); up=lambda a:a.ctypes.data_as(U) if a is not None else None
CEL=10.; X5,Y5=5000.,4800.; HM=700.
def _mm(n,f): # se guarda una vez y se comparte entre procesos
    p=D+'rel/'+n+'.npy'
    if not os.path.exists(p): np.save(p+'.t%d.npy'%os.getpid(),f()); os.replace(p+'.t%d.npy'%os.getpid(),p)
    return np.load(p,mmap_mode='r')
def _ruido():
    r=np.random.default_rng(3); n=1024; f=np.fft.fft2(r.normal(0,1,(n,n))); k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)); f*=np.exp(-(k/260.)**2)*(1-np.exp(-(k/90.)**2)); z=np.real(np.fft.ifft2(f)); return (z/z.std()/2.2).astype(np.float32)
def _n3():
    M=128; r=np.random.default_rng(12); a=np.fft.fftfreq(M)*M; k=np.sqrt(a[:,None,None]**2+a[None,:,None]**2+a[None,None,:]**2); k[0,0,0]=1; o=0
    f=np.fft.fftn(r.normal(0,1,(M,M,M)))*k**-2.15*(k>=1.5)*np.exp(-(k/40)**2); z=np.real(np.fft.ifftn(f)); return (z/z.std()/2.6).clip(-1.2,1.2).astype(np.float32)
@lru_cache(1)
def base():
    png=lambda n:(lambda:np.ascontiguousarray(cv2.imread(D+'sat/%s.png'%n)[...,::-1])); return _mm('h5',None),_mm('limpia',png('limpia')),_mm('invierno',png('invierno')),_mm('ruido',_ruido),_mm('mat',None),[_mm(q,None) for q in ('copas','hierba','roca')]
@lru_cache(1)
def base10(): # relieve y foto a 10 m desde la esquina noroeste, para los cálculos en metros/10
    h=np.load(D+'sat/dem10.npy'); return np.ascontiguousarray(np.where(h<0,0,h).astype(np.float32)),base()[1],base()[2],None
@lru_cache(4)
def cielo(az,el,cov): # panorámica con nubes de verdad, una por luz; se guarda
    def f():
        W,H=4096,1024; n3=_mm('n3',_n3); s=sol(az,el); o=np.empty((H,W,4),np.float32); B=np.linspace(0,H,33).astype(int)
        with ThreadPoolExecutor(4) as p: list(p.map(lambda a:_c.cielo(fp(n3),fp(s),ctypes.c_float(cov),ctypes.c_float(az*400.),ctypes.c_float(el*900.),W,H,int(B[a]),int(B[a+1]),fp(o)),range(32)))
        o[...,3]=np.where(o[...,3]>139,cv2.GaussianBlur(np.minimum(o[...,3],60),(0,0),6),o[...,3]); o[...,:3]=cv2.GaussianBlur(o[...,:3],(0,0),.8); m=[o]
        while len(m)<5: m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return np.concatenate([x.ravel() for x in m])
    return _mm('cielo_%d_%d_%d'%(az,el,round(cov*100)),f)
@lru_cache(2)
def _esp(L,lo,hi,sem,viento=13.,az=115.): # espectro del oleaje (Phillips) para una baldosa de L metros
    n=512; k1=np.fft.fftfreq(n,L/n)*2*np.pi; kx,ky=np.meshgrid(k1,k1); k=np.hypot(kx,ky); k[0,0]=1; r=np.random.default_rng(sem); La=viento**2/9.81; c=(kx*math.sin(math.radians(az))-ky*math.cos(math.radians(az)))/k; ph=np.exp(-1/(k*La)**2)/k**4*(.18+.82*np.abs(c)**2.2)*np.where(c<0,.35,1)*(k>=2*np.pi/lo)*(k<2*np.pi/hi); ph[0,0]=0
    h=np.sqrt(ph/2)*(r.normal(0,1,(n,n))+1j*r.normal(0,1,(n,n))); return h,kx,ky,k,np.sqrt(9.81*k)
@lru_cache(2)
def mar(t): # dos baldosas de oleaje calculadas para el instante t, con sus niveles
    S=[]
    for L,lo,hi,sem,rms in ((900.,420.,7.,2,.085),(83.,7.,.5,3,.115)):
        h,kx,ky,k,w=_esp(L,lo,hi,sem); H=h*np.exp(1j*w*t)+np.conj(np.roll(h[::-1,::-1],(1,1),(0,1)))*np.exp(-1j*w*t); q=np.fft.ifft2(1j*kx*H+1j*(1j*ky*H)); sx,sy=q.real,q.imag; f=np.fft.ifft2(k*H).real
        e=rms*math.sqrt(2)/_nm(L,lo,hi,sem); sx*=e; sy*=e; f=np.clip(f/_nf(L,lo,hi,sem)-1.7,0,2)
        a=np.stack([sx,sy,f,np.zeros_like(f)],-1).astype(np.float32); o=[a]; v=(a[...,0]**2+a[...,1]**2)
        while o[-1].shape[0]>2: b=cv2.resize(o[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); v=cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); b[...,3]=np.maximum(v-b[...,0]**2-b[...,1]**2,0); o.append(b)
        S.append(np.concatenate([x.ravel() for x in o]))
    return S
@lru_cache(4)
def _nm(*a): h,kx,ky,k,w=_esp(*a); q=np.fft.ifft2(1j*kx*h-ky*h); return float(np.sqrt((np.abs(q)**2).mean())*1.414)
@lru_cache(4)
def _nf(*a): h,kx,ky,k,w=_esp(*a); H=h+np.conj(np.roll(h[::-1,::-1],(1,1),(0,1))); return float(np.fft.ifft2(k*H).real.std())
def cam(o,mira,fov=50.,rol=0.,W=1920,H=1080):
    # x este, y sur, z arriba (metros desde la esquina noroeste)
    o,mira=np.array(o,float),np.array(mira,float); d=mira-o; d/=np.linalg.norm(d); de=np.cross([0,0,1.],d); de/=np.linalg.norm(de); ar=np.cross(d,de); ar=ar if ar[2]>0 else -ar
    c,s=math.cos(rol),math.sin(rol); de,ar=de*c+ar*s,ar*c-de*s; f=W/2/math.tan(math.radians(fov/2)); return np.array([*o,*de,*ar,*d,f,W/2,H/2],np.float32)
def sol(az,el): a,e=math.radians(az),math.radians(el); return np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)],np.float32)
DEF=dict(lejos=60000,t=0,bruma=1/38000,techo=160,niebla=0,amb=.75,luz=2.1,olas=1.,espuma=1.,otono=0,ex=1.25,noche=0,alt_l=0,bri_l=1,nubes=.35,hn=0,modo=0,fx=0,fy=0,fr=0,fi=0,corte=-1,det=1.,gb=0,cb=(.42,.47,.52),fc=1)
def _dl(): # distancia a tierra, con margen, para que los rayos salten el mar abierto
    h=np.load(D+'rel/h5.npy',mmap_mode='r'); m=h.shape[0]//8,h.shape[1]//8; t=np.zeros(m,np.uint8)
    for j in range(m[0]): t[j]=(np.asarray(h[j*8:j*8+8,:m[1]*8])>0).reshape(8,m[1],8).any((0,2))
    return np.maximum(0,cv2.distanceTransform(1-t,cv2.DIST_L2,5)*40*.95-90).astype(np.float32)
_dd=[]
def pinta(c,s,letras=None,W=1920,H=1080,ss=2,prof=False,**k):
    if not _dd: a=_mm('dl40',_dl); _dd.append(np.ascontiguousarray(a)); _l.pon_dl(fp(_dd[0]),a.shape[1],a.shape[0])
    p={**DEF,**k}; h,co,c2,nz,mat,dt=base(); P=np.array([p['lejos'],p['t'],p['bruma'],p['techo'],p['niebla'],p['amb'],p['luz'],p['olas'],p['espuma'],p['otono'],p['ex'],p['noche'],p['alt_l'],p['bri_l'],p['nubes'],p['hn'],p['modo'],p['fx'],p['fy'],p['fr'],p['fi'],p['corte'],p['det'],p['gb'],*p['cb'],p['fc']],np.float32)
    az=math.degrees(math.atan2(s[0],-s[1]))%360; el=math.degrees(math.asin(s[2])); a0=p.get('sc') or (az,el,p['nubes']); ci=cielo(int(round(a0[0]/8)*8%360),max(4,int(round(a0[1]/4)*4)),round(a0[2],1)) # sc fija el cielo cuando el sol o las nubes cambian dentro del plano
    g=G(fp(h),up(co),up(c2),up(letras),fp(nz),up(mat),(F*3)(*[fp(x) for x in dt]),fp(ci),(F*2)(*[fp(x) for x in mar(round(p['t'],3))]),co.shape[1],co.shape[0],nz.shape[0],h.shape[1],h.shape[0],4096,1024,CEL,X5,Y5); o=np.empty((H,W,3),np.float32); d=np.empty((H,W),np.float32) if prof else None
    _l.isla(ctypes.byref(g),fp(c),fp(s),fp(P),ctypes.c_float(HM*p['ex']+max(0,p['alt_l'])+2),W,H,0,H,ss,fp(o),fp(d) if prof else None); return (o,d) if prof else o
def tono(o,exp=1.25,sat=.92,tinte=(1.,1.,1.),gam=1.55):
    o=np.maximum(o*exp,0); x=np.clip((o*(2.51*o+.03))/(o*(2.43*o+.59)+.14),0,1); g=x@np.array([.3,.59,.11],np.float32); x=g[...,None]+(x-g[...,None])*sat; return np.clip(x*np.array(tinte,np.float32),0,1)**(1/gam)
