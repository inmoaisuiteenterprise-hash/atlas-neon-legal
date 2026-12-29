"""voy.py: motor del Voynich. Cámara de verdad sobre páginas reales: pergamino con relieve, luz de vela, profundidad de campo y tinta que se separa, se borra o se enciende.
Mundo: x 0..1 (ancho de página), y 0..alto/ancho hacia abajo, z hacia la cámara."""
import cv2,numpy as np,math,os,functools
f32=np.float32; W,H=1920,1080; cv2.setNumThreads(1); PG=os.environ.get('PG','/tmp/voy/pg/')
YY,XX=np.mgrid[0:H,0:W].astype(f32); Q=4; hY,hX=np.mgrid[0:H//Q,0:W//Q].astype(f32)*Q+(Q-1)/2
up=lambda a:cv2.resize(a.astype(f32),(W,H),interpolation=cv2.INTER_LINEAR); B=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); mz=lambda a,b,k:a+(b-a)*k
def ease(k): k=min(1,max(0,k)); return k*k*k*(k*(6*k-15)+10)
def suave(k,e=.2): k=min(1,max(0,k)); return (1-e)*k+e*(k*k*(3-2*k))
def ruta(K,k): # claves (k, valores...) con spline monótona suave
    n=max(map(len,K)); K=np.array([tuple(r)+(0.,)*(n-len(r)) for r in K],float); x=K[:,0]; o=[]
    for c in range(1,K.shape[1]):
        y=K[:,c]
        if len(x)==2: o.append(y[0]+(y[1]-y[0])*(k-x[0])/(x[1]-x[0])); continue
        h=np.diff(x); d=np.diff(y)/h; m=np.r_[d[0],[0 if a*b<=0 else 3*(hb+ha)/((2*hb+ha)/a+(hb+2*ha)/b) for a,b,ha,hb in zip(d[:-1],d[1:],h[:-1],h[1:])],d[-1]]; i=int(np.clip(np.searchsorted(x,k)-1,0,len(h)-1)); t=(k-x[i])/h[i]; o.append((2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*y[i+1]+(t**3-t*t)*h[i]*m[i+1])
    return o
@functools.lru_cache(8)
def ruido(n=1024,cel=8,sem=1,octs=5):
    r=np.random.default_rng(sem); fx=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(fx,fx)); k[0,0]=1; s=np.where((k>=cel*.6)&(k<cel*2**octs),k**-1.75,0.); z=np.real(np.fft.ifft2(np.fft.fft2(r.normal(0,1,(n,n)))*s)); return np.clip(.5+z/z.std()*.21,0,1).astype(f32)
class Pag: pass
LIN=2.2
@functools.lru_cache(10)
def pag(n,rel=1.,plano=False):
    """carga la página; saca tinta, pergamino limpio y relieve"""
    p=Pag(); a=cv2.imread(n if '/' in n else PG+n+'.jpg')[...,::-1]; h,w=a.shape[:2]; p.w,p.h,p.asp=w,h,h/w; g=a.astype(f32).mean(2)/255; e=w/2000
    s=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); fo=cv2.morphologyEx(s,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(13*e)|1,)*2)); fo=cv2.resize(B(fo,2.5*e),(w,h),interpolation=cv2.INTER_CUBIC).astype(f32)
    ink=np.clip((fo.mean(2)/255-g-.07)/.20,0,1); p.ink=(ink*255).astype(np.uint8)
    f=ruido(1024,60,5); y,x=np.mgrid[0:h,0:w].astype(f32); gr=cv2.remap(f,np.mod(x/e*.9,1024),np.mod(y/e*.9,1024),1,borderMode=cv2.BORDER_WRAP)
    p.lim=np.clip(fo+(gr-.5)[...,None]*16,0,255).astype(np.uint8); p.rgb=a
    # relieve fino: grano de la piel + tinta apenas hundida; ondas grandes de pergamino
    fi=(g-B(g,6*e))*.8*(1-ink)+(gr-.5)*.10-ink*.05; fi=B(fi,1.1*e); nx=-cv2.Sobel(fi,5,1,0,ksize=3)/8*w*.0042*rel; ny=-cv2.Sobel(fi,5,0,1,ksize=3)/8*w*.0042*rel; p.n=np.dstack([np.clip(nx,-1,1),np.clip(ny,-1,1)]).astype(np.float16).astype(f32)
    p.z=None if plano else _ondas(sum(map(ord,n))%97,p.asp); p.mips={}; return p
def _ondas(sem,asp): # altura suave de la hoja, 256 px de ancho
    n=ruido(1024,2,sem+3,3)[:int(256*asp)+1,:256]; n=B(n,9)-.5; x=np.linspace(0,1,256)[None]; return (n*.075+.05*np.exp(-x/.10)*0-.045*np.exp(-x/.07)).astype(f32)
def mip(p,q,e): # imagen q a la escala adecuada para que cada píxel de pantalla vea un píxel de textura
    l=max(0,int(math.floor(math.log2(max(e,1))+.35)))
    if l==0: return getattr(p,q),1.
    if (q,l) not in p.mips: a=getattr(p,q); p.mips[q,l]=cv2.resize(a,(max(1,p.w>>l),max(1,p.h>>l)),interpolation=cv2.INTER_AREA)
    return p.mips[q,l],1/2**l
def camara(u,v,an,inc=0.,gi=0.,rol=0.,fo=1.7): # mira a (u,v) de la hoja; an=ancho visible; inc=inclinación hacia el lector; gi=rodeo
    d=an*fo; ci,si=math.cos(inc),math.sin(inc); cg,sg=math.cos(gi),math.sin(gi); adel=np.array([-sg*si,-cg*si,-ci]); der=np.array([cg,-sg,0.]); aba=np.cross(der,adel); 
    if rol: c,s=math.cos(rol),math.sin(rol); der,aba=der*c+aba*s,aba*c-der*s
    return dict(o=np.array([u,v,0.])-adel*d,f=adel,r=der,a=aba,fo=fo*W,d=d)
def rayos(c,q=True):
    X,Y=(hX,hY) if q else (XX,YY); a=(X-W/2)/c['fo']; b=(Y-H/2)/c['fo']; return [c['f'][i]+a*f32(c['r'][i])+b*f32(c['a'][i]) for i in range(3)]
def corta(c,p,z0=0.): # punto de la hoja que ve cada píxel (a 1/Q) y distancia
    R=rayos(c); o=c['o']; z=z0; k=np.minimum(R[2],-1e-3)
    for _ in range(4 if p.z is not None else 1):
        t=(z-o[2])/k; x=o[0]+t*R[0]; y=o[1]+t*R[1]
        if p.z is None: break
        n=p.z.shape[1]; z=z0+cv2.remap(p.z,(x*n).astype(f32),(y*n).astype(f32),1,borderMode=cv2.BORDER_REPLICATE)
    return x.astype(f32),y.astype(f32),t.astype(f32),R
def muestra(p,q,x,y,e,borde=0):
    m,s=mip(p,q,e); return cv2.remap(m,x*(p.w*s)-.5,y*(p.w*s)-.5,cv2.INTER_CUBIC if e<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT if not borde else cv2.BORDER_REPLICATE)
class Vista: pass
def hoja(p,c,tinta=None,fondo=(0,0,0)):
    """vista de la hoja sin iluminar. tinta(vista)->0..1: cuánta tinta queda en cada punto"""
    o=Vista(); x,y,t,R=corta(c,p); o.c=c; o.x,o.y,o.t=up(x),up(y),up(t); e=c['d']/(c['fo'])*p.w; o.e=e; o.px=W/(c['d']/c['fo']*W); a=muestra(p,'rgb',o.x,o.y,e).astype(f32)/255
    o.ink=muestra(p,'ink',o.x,o.y,e).astype(f32)/255
    if tinta is not None: q=tinta(o); l=muestra(p,'lim',o.x,o.y,e,1).astype(f32)/255; o.q=q; k=np.clip(o.ink*3.,0,1)*(1-q); k=np.maximum(k,B(k,1.2)); a=a*(1-k[...,None])+l*k[...,None]
    o.alb=np.clip(a,0,1)**LIN; bo=np.minimum(np.minimum(o.x,1-o.x),np.minimum(o.y,p.asp-o.y)); o.m=np.clip(bo*p.w/max(e,1)+.5,0,1); n=muestra(p,'n',o.x,o.y,max(e,1.)); 
    if p.z is not None: k=256; gx=cv2.Sobel(p.z,5,1,0,ksize=3)/8*k; gy=cv2.Sobel(p.z,5,0,1,ksize=3)/8*k; n=n+np.dstack([-cv2.remap(g,o.x*k,o.y*k,1,borderMode=cv2.BORDER_REPLICATE) for g in (gx,gy)])
    o.n=n; o.p=p; o.bo=bo; return o
def vela(t,s=0.): return .012*math.sin(t*1.3+s)+.008*math.sin(t*2.9+s*2)+.004*math.sin(t*5.1+s) # vaivén lento, nunca parpadeo
def ilumina(o,L,fz=1.,col=(1.,.66,.36),amb=(.008,.012,.020),r=None,z=0.): # L=(x,y,z) de la vela en la hoja
    vx,vy=L[0]-o.x,L[1]-o.y; vz=L[2]-z; d2=vx*vx+vy*vy+vz*vz; iv=1/np.sqrt(d2); nn=1/np.sqrt(1+o.n[...,0]**2+o.n[...,1]**2); di=np.clip((o.n[...,0]*vx+o.n[...,1]*vy+vz)*nn*iv,0,None); s=di*fz*L[2]**2/d2; 
    if r: s=s*np.exp(-((vx*vx+vy*vy)/(r*r))**1.2)
    im=o.alb*(s[...,None]*np.array(col,f32)+np.array(amb,f32)); o.luz=s; return im*o.m[...,None]
def enfoca(im,o,cerca=None,ap=1.,tope=11.): # profundidad de campo; cerca=distancia enfocada
    f=cerca if cerca is not None else o.c['d']; k=np.clip(np.abs(1/f-1/np.maximum(o.t,1e-3))*f*ap*26,0,tope); L=[im]; s=[0,2.2,5.,tope]; 
    for q in s[1:]: z=max(1,int(q/2)); L.append(up3(B(cv2.resize(im,(W//z,H//z),interpolation=cv2.INTER_AREA),q/z)))
    r=im
    for i in range(3): a=np.clip((k-s[i])/(s[i+1]-s[i]),0,1)[...,None]; r=r*(1-a)+L[i+1]*a if i else im*(1-a)+L[1]*a
    return r
up3=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
_vi=1-.55*np.clip(((XX/W-.5)**2*1.15+(YY/H-.5)**2*1.3)*2.1,0,1)**1.35
def revela(im,exp=1.,vi=1.,halo=.10,sat=1.): # lineal → pantalla, con halo suave
    im=np.maximum(im,0)*exp; b=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA); im=im+up3(B(b,9))*halo+up3(B(b,3))*halo*.5
    if sat!=1: g=im.mean(2,keepdims=True); im=g+(im-g)*sat
    im=im*(1-vi+vi*_vi)[...,None]; x=np.maximum(im,0); x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
def motas(t,n=70,sem=2,L=(.5,.5),r=.5,a=.5): # polvo que flota en la luz
    g=np.random.default_rng(sem); c=np.zeros((H//2,W//2),f32); 
    for q in g.uniform(0,1,(n,7)):
        z=.3+q[0]; x=((q[1]+(.006+.012*q[2])*t*(1 if q[3]>.5 else -1)+.012*math.sin(t*.5+q[4]*9))%1.1-.05)*W/2; y=((q[5]-(.004+.01*q[6])*t+.010*math.sin(t*.4+q[2]*9))%1.1-.05)*H/2; d=((x/(W/2)-L[0])*1.78)**2+(y/(H/2)-L[1])**2; b=math.exp(-d/(r*r))*(.25+.75*q[4]**3)*(.6+.4*math.sin(t*(.6+q[3])+q[1]*20)); 
        if b>.02: R=.7+2.6*q[6]**4*z; cv2.circle(c,(int(x*16),int(y*16)),int(R*16),b/(1+R*.6),-1,cv2.LINE_AA,4)
    return up(B(c,.8))[...,None]*np.array([1.,.72,.42],f32)*a*.5
def flota(p,c,alt,x0=0,y0=0): # tinta despegada de la hoja a la altura alt
    x,y,t,R=corta(c,p,alt); x,y=up(x),up(y); e=(c['d']-alt)/c['fo']*p.w; return muestra(p,'ink',x-x0,y-y0,e).astype(f32)/255,x,y
def sombra(im,lo,op): return im
def guarda(n,im): cv2.imwrite(n,(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95])
