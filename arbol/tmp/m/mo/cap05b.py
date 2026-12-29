from util import *; import mesa as ME
from cap04 import rec
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
@plano
def H05c(t,D): # el mar rompe y la carta del capitán se deshace en el agua
    im=Clip('oscar3',.6)(t); g=noche(zoom(im,2.0+.10*t/D,.03,.66,.012*math.sin(t*1.7),14*math.sin(t*2.2),18*math.sin(t*1.5)),(.74,.88,1.04),.72,1.45)
    if 'c' not in _c: a=cv2.imread(D_+'tex/pag187.jpg',0); h,w=a.shape; _c['c']=1-cv2.GaussianBlur(cv2.resize(a,(1760,int(h*1760/w))),(0,0),.8).astype(f32)/255
    m=_c['c']; L=gris(im); y0=1110-14*t; k=min(1,max(0,(t-1.55)/2.05)); dis=cv2.GaussianBlur(L,(0,0),14)-.35; n=cv2.resize(nube(t*40,0,1.5,7),(W,H)); a_=9+70*k*k; u=XX*.90-36+dis*a_+(n-.5)*90*k*k; vb=YY*.88+y0; v=vb+dis*a_*.6-26*k*k # primero se lee; luego la tinta se diluye y se la lleva la espuma
    q=cv2.remap(m,u.astype(f32),v.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); q=np.clip((q-.52)*3.4,0,1)*sm(66,84,u)*sm(1491,1499,vb)*sm(1636,1622,vb)
    if k>0: b=cv2.GaussianBlur(q,(0,0),.3+13*k**1.5); q=q*(1-sm(0,.55,k+.6*(n-.5)))+b*(1+1.6*k)*sm(0,.30,k)*(1-min(1,k*1.6)+min(1,k*1.6)*sm(.28,.62,L)*1.5)
    q=q*sm(0,.45,t)*sm(1.12,.62,k+.5*(n-.5)); som=cv2.GaussianBlur(q,(0,0),9)
    return fin(np.clip(g,0,1)*(1-.34*np.clip(som*1.6,0,1))[...,None]*(1-.75*q[...,None])+q[...,None]*np.array([.98,.92,.78],f32)*(.70+.42*L)[...,None],.9)
@plano
def H05d(t,D): # la ración; diecinueve sombras se van cerrando sobre ella
    k=suave(t/D,.2); o=mesa3('h05d',dict(cal=1.15,frio=.62),cx=.5+.01*k,cy=.52-.02*k,z=1.05+.20*k,px=mz(.10,-.08,k),py=.03*k,pz=.25*k,rol=.015*(1-k)); a=1.; X=(hX-W*.5)/W*1.8; Y=(hY-H*.60)/H*1.65; r=np.hypot(X,Y); th=np.arctan2(Y,X); s=np.ones_like(X)
    for i in range(19):
        e=ease((t-.25-i*.055)/3.6); g=1.+.16*math.sin(i*3.7); r0=mz(1.5,.50+.09*math.sin(i*5.),e); c=2*math.pi*(i+.35*math.sin(i*7.3))/19+.02*math.sin(t*.8+i); dx=((th-c+math.pi)%(2*math.pi)-math.pi)*r; da=np.abs(dx-.010*math.sin(i*2.3)); q=(r-r0)/g
        cab=sm(1.18,.86,np.hypot(q/.048,(dx-.010*math.sin(i*2.3))/(.036*g))); an=g*(.019+.071*sm(.040,.105,q)-.012*sm(.16,.5,q)); cu=sm(an+.010,an-.010,da)*sm(.02,.05,q); s=np.minimum(s,1-.80*np.maximum(cab,cu)*sm(1.5,1.2,r0)) # cabeza, cuello y hombros de cada persona
    s=up(cv2.GaussianBlur(s.astype(f32),(0,0),1.7))[...,None]; return fin(o.im*(.10+.90*s)*np.array([1.03,1,.96],f32),.9)
@plano
def H05e(t,D): # fría; una cerilla se enciende y es la única luz
    if t>=3.35: u=t-3.35; return fin(grada(zoom(Clip('v087_0',3.35)(u),1.42+.10*u/2.6,.60,.12,.01*math.sin(t*2)),.80,1.15,.96,tin=(1.06,.97,.84)),.9)
    f=0 if t<3.35 else min(1.,(t-3.35)/.10)*(1+1.5*math.exp(-(t-3.35)*5))*(.9+.07*math.sin(t*13)+.05*math.sin(t*21.3)); k=suave(t/D,.2); o=mesa3('h05e',dict(cal=1.55*f+.16*(1-min(1,f)),frio=mz(3.6,1.1,sm(3.2,3.6,t))),cx=.52-.03*k,cy=.52,z=1.20+.20*k,px=mz(-.10,.10,k),pz=.3*k); im=o.im
    if f: im=im+np.exp(-((XX-W*1.02)**2+(YY-H*.10)**2)/(2*640**2))[...,None]*np.array([.42,.20,.07],f32)*f; im=chispas(im,t-3.35,26,(.98,.55),.25,9,fz=.8*math.exp(-(t-3.35)*.8),alto=.6)
    return fin(im,.9)
