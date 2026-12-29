from capa import *; import capa,math
from vuelos import V as VU,TO,tono,pinta,cam,sol,S,B,vuelo
from cap01 import aire,letra_mask,ft,ND,SA,MO
from PIL import Image,ImageDraw,ImageFont
import subprocess,functools
def ruta(K): return S(*K) # interpolación suave por claves
def gr(nom,K,k,recorte=None): # K: (k,cx,cy,z,px,py,pz[,rol])
    K=[tuple(x)+(0,)*(8-len(x)) for x in K]; q=S(*K)(k); return vista(carga(nom,recorte),q[0],q[1],q[2],q[3],q[4],q[5],rol=q[6] if len(q)>6 else 0.)
def noche(im,az=(.55,.78,1.12),e=.42,c=1.25): g=gris(im)[...,None]; x=(g*.72+im*.28)*e; return np.clip((x-.04)*c+.02,0,1)*np.array(az,f32)
def foto(o,sat=.5,con=1.2,exp=.8,**k): return grada(o.im,sat,con,exp,**k)
def rayo(im,t,ts,o=None,fz=1.15): # relámpagos en los instantes ts
    p=lambda u:0. if u<=0 else (lambda k:k*k*(3-2*k))(min(1.,u/.13))*math.exp(-max(0,u-.13)*5.5); f=sum(p(t-a)+.32*p(t-a-.24) for a in ts); return im*(1+fz*f)+np.array([.05,.07,.10],f32)*f*.6,f
def mundo(d,c): # profundidad (distancia por el rayo) + cámara → coordenadas x,y,z a 1/2
    q=2; dd=d[::q,::q]; X=XX[::q,::q]+.5-c[13]; Y=YY[::q,::q]+.5-c[14]; R=c[3:12]; v=[R[i]*X-R[3+i]*Y+R[6+i]*c[12] for i in range(3)]; n=np.sqrt(v[0]**2+v[1]**2+v[2]**2); return [c[i]+v[i]/n*dd for i in range(3)]
def proyector(d,c,desde,hacia,fov,mask,bl=0): # texto proyectado sobre el relieve desde otro punto: se dobla con la montaña
    p=cam(desde,hacia,fov,W=mask.shape[1],H=mask.shape[0]); P=mundo(d,c); q=[P[i]-p[i] for i in range(3)]; z=sum(q[i]*p[9-3+i+0] if False else q[i]*p[6+3+i-0] for i in range(3)) if False else sum(q[i]*p[9+i] for i in range(3)); x=sum(q[i]*p[3+i] for i in range(3)); y=-sum(q[i]*p[6+i] for i in range(3)); z=np.maximum(z,1); u=p[13]+x/z*p[12]; v=p[14]+y/z*p[12]; m=cv2.GaussianBlur(mask,(0,0),bl) if bl else mask
    r=cv2.remap(m,u.astype(f32),v.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return cv2.resize(np.where(z>1,r,0).astype(f32),(W,H))
def sacude(t,a=1.,s=0): return a*(math.sin(t*2.1+s)+.5*math.sin(t*4.7+1.3+s)+.25*math.sin(t*9.1+s*2))/1.75
class Clip: # metraje real, leído con ffmpeg y con acceso por fotograma
    _c={}
    def __new__(cls,n,a=0.):
        k=(n,round(a,2))
        if k not in cls._c:
            if len(cls._c)>1: cls._c.pop(next(iter(cls._c)))
            s=super().__new__(cls); uso('clip',n); s.n=n;s.a=a;s.p=None;s.i=-1; cls._c[k]=s
        return cls._c[k]
    def __call__(self,t):
        i=max(0,int(round(t*30)))
        if self.p is None or i<self.i or i>self.i+45:
            if self.p: self.p.kill()
            self.p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(self.a+i/30),'-i',D+f'clips/{self.n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-'],stdout=subprocess.PIPE); self.i=i-1
        while self.i<i:
            b=self.p.stdout.read(W*H*3)
            if len(b)<W*H*3: break
            self.f=np.frombuffer(b,np.uint8).reshape(H,W,3); self.i+=1
        return self.f.astype(f32)/255
def zoom(im,z=1.,cx=.5,cy=.5,rol=0.,dx=0,dy=0): M=cv2.getRotationMatrix2D((cx*W,cy*H),math.degrees(rol),z); M[:,2]+=(dx,dy); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def mezcla(a,b,k): return a*(1-k)+b*k if not isinstance(k,np.ndarray) else a*(1-k[...,None])+b*k[...,None]
@functools.lru_cache(6)
def _mal(sem): r=np.random.default_rng(sem); return cv2.resize(cv2.GaussianBlur(r.normal(0,1,(H//2,W//2)).astype(f32),(0,0),1.2),(W,H))
def textura(im,h,lx,ly,lz,luzc=(1.05,.94,.78),amb=.10,esp=.0,r=.9,f=1.2): # superficie con relieve h(px) y albedo im, luz en px
    nx=-cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; ny=-cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8; n=1/np.sqrt(nx*nx+ny*ny+1); vx,vy=lx-XX,ly-YY; L=1/np.sqrt(vx*vx+vy*vy+lz*lz); di=np.clip((nx*vx+ny*vy+lz)*n*L,0,None); ca=1/(1+(vx*vx+vy*vy)/(r*W)**2)**1.5; s=di*ca*f; o=im*(s[...,None]*np.array(luzc,f32)+amb*np.array([.7,.9,1.2],f32))
    if esp: hz=lz*L+1; q=np.clip((nx*vx*L+ny*vy*L+n*0+hz*1)*n/np.sqrt((vx*L)**2+(vy*L)**2+hz**2),0,1)**70; o=o+(q*ca*esp)[...,None]*np.array(luzc,f32)
    return o

def niebla2(t,esc=3.,sem=5,vx=70,vy=8): # campo suave de niebla, sin bordes duros
    a=nube(t*vx,t*vy,esc*2.2,sem); b=nube(t*vx*1.5+300,t*vy,esc*1.1,sem+3); return cv2.resize(cv2.GaussianBlur(.65*a+.35*b,(0,0),7),(W,H))
