import madera
from util import *; import mesa as ME

P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
vuelo('h03a',[(0,34500,41500,2600,24500,36300,300),(1,31500,42500,2100,24300,36300,340)],40,[(0,70,16.),(1,-62,13.)],dict(luz=2.1,nubes=.4,bruma=1/50000))
@functools.lru_cache(4)
def _cum(tx,cx=24300,cy=36300,al=2300,an=6400): # cifra tendida sobre las cumbres, legible mirando al noroeste
    from isla import base10 as base
    h=base()[0]; o=np.zeros(h.shape,np.uint8); K=4; im=Image.new('L',(an//10*K,al//10*K)); f=ft('NewsreaderDisplay-Medium.ttf',int(al/10*K*1.18)); ImageDraw.Draw(im).text((an//20*K,al//20*K),tx,255,f,'mm'); a=im.rotate(58,expand=True,resample=Image.BICUBIC); a=np.asarray(a.resize((a.width//K,a.height//K),Image.LANCZOS)); y,x=cy//10-a.shape[0]//2,cx//10-a.shape[1]//2; o[y:y+a.shape[0],x:x+a.shape[1]]=a; return np.ascontiguousarray(o)
@plano
def H03a(t,D): # el sol retrocede; la nieve de 1865 se derrite y queda 1864
    k=suave(t/D,.15); im,d,c=aire('h03a',k,t,prof=True); q0=VU['h03a'](0,0)[0]; tx='1865' if t<.50*D else '1864'
    if tx not in _c: _c[tx]=letra_mask(tx,560,2400,900)
    from fuego import emerge
    n=cv2.resize(ruido(1024,6,41),(2400,2400))[:900]; b=(1-sm(.28*D,.50*D,t)) if tx=='1865' else sm(.50*D,.74*D,t); r=sm(1-b-.12,1-b+.12,n*.9+.05)*(b>0) # la cifra se deshace y se rehace como nieve
    return fin(emerge(im,d,c,_c[tx],(24300,36100,900),5600,1.-sm(.30*D,.50*D,t)*sm(.74*D,.5*D,t),q0[:2],t,rev=r.astype(f32)),.7)
@plano
def H03b(t,D): # el naufragio, con lluvia, relámpagos y un golpe de mar
    r=.030*math.sin(t*1.5); k=t/D; o=gr('c005',[(0,.50,.56,1.10,.09,0,0,0),(.5,.42,.50,1.28,-.02,.02,.18,0),(1,.36,.44,1.50,-.09,.04,.42,0)],k); o2=vista(carga('c005'),*S((0,.50,.56,1.10),(.5,.42,.50,1.28),(1,.36,.44,1.50))(k),*S((0,.09,0,0),(.5,-.02,.02,.18),(1,-.09,.04,.42))(k),rol=r); im=grabado(o2,(.42,.56,.74),(.80,.74,.62))*luz(o2,.40,.38,.60,.34,.72); im=bruma(im,o2,t,.55,(.34,.40,.46),(260,-20),2.4,.4); im,f=rayo(im,t,(1.1,4.4,7.3)); im=lluvia(im,t,.42,.34)
    return fin(zoom(im,1.03,rol=0,dy=9*math.sin(t*1.5+.6)))
CARA=[(.53,.465,.125,.075),(.645,.26,.10,.075),(.44,.225,.10,.075),(.215,.25,.10,.075),(.245,.605,.13,.075)] # Musgrave, Raynal, McLaren, Harris y Forgès
_gx=lambda x:(1500+2803*x)/5803 # c609: la lámina con margen a los lados para que quepan los cinco
@plano
def H03c(t,D): # la luz va presentando a los cinco y la cámara se aleja hasta verlos juntos
    T=[0,1.15,1.95,2.70,3.75,9]; q=S((0,.53,.455,4.35,.05,.02),(1.0,.54,.44,4.18,.03,.02),(1.7,.63,.285,4.45,-.05,-.02),(2.55,.45,.25,4.35,.03,-.03),(3.35,.25,.28,4.2,.04,.01),(4.25,.27,.605,3.7,.04,.03),(4.6,.30,.60,3.4,.03,.02),(5.65,.44,.45,1.62,.02,.02),(D*.93,.47,.437,1.40,0,0),(D,.475,.436,1.38,-.02,0))(t); o=vista(carga('c609'),_gx(q[0]),q[1],q[2],q[3],q[4],.10); im=grabado(o,(.50,.60,.70),(1.,.87,.68)); w=sm(4.7,5.6,t); a=np.zeros((H//4,W//4),f32); u=(o.u*5803-1500)/2803
    for i,(x,y,rx,ry) in enumerate(CARA): b=sm(T[i]-.25,T[i]+.2,t)*(1-sm(T[i+1]-.15,T[i+1]+.35,t)); a+=b*np.exp(-(((u-x)/rx)**2+((o.v-y)/ry)**2))
    g=np.exp(-(np.maximum(np.abs(u-.46)-.37,0)/.075)**2) # los lados se apagan antes de llegar al papel en blanco
    return fin(im*up((.16+.95*np.clip(a,0,1)*(1-w)+.92*w)*(.03+.97*g))[...,None])
@plano
def H03d(t,D): # el pecio grabado en 1869 se vuelve la foto de sus restos
    k=suave(t/D,.15); o=gr('c013',[(0,.50,.66,1.0,.06,0,0),(1,.50,.44,1.45,-.06,.02,.25)],k); a=grabado(o)*luz(o,.5,.45,.62,.36,.95); a=bruma(a,o,t,.6,(.50,.56,.60),(36,-3),2.8,.4)
    if t<D*.55: return fin(a)
    o=gr('f053',[(0,.42,.56,1.55,.05,0,0),(1,.40,.52,1.18,-.07,0,.2)],(t-D*.55)/(D*.45)); b=foto(o,.5,1.2,.82,tin=(1.04,1.,.92)); b=bruma(b,o,t,.6,(.52,.56,.58),(36,-3),2.8,.4); n=up(nube(100,60,2.4,9,3)); m=sm(-.12,.12,(t-D*.62)/(D*.16)*1.3-.15-n); return fin(mezcla(a,b,m))
def _dintel():
    if 'dn' in _c: return _c['dn']
    im=Image.new('L',(3000,1300)); d=ImageDraw.Draw(im); f=ft(ND,330); d.text((1500,640),'EPIGWAITT',255,f,'mm'); m=np.asarray(im,f32)/255; al,h=madera.tabla(); r=np.random.default_rng(8)
    dt=cv2.GaussianBlur(cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5),(0,0),1.6); w=cv2.GaussianBlur(r.normal(0,1,m.shape).astype(f32),(0,0),14); w/=w.std(); h=h-np.minimum(dt,20)*2.4*(1+.10*w); al=al*(1-.45*np.clip(cv2.GaussianBlur(m,(0,0),2),0,1))[...,None]
    _c['dn']=(np.clip(al,.01,1).astype(f32),h.astype(f32),m); return _c['dn']
@plano
def H03e(t,D): # la cabaña del grabado y su nombre tallado en el dintel, encendido desde dentro
    c1=D*.52
    if t<c1: k=suave(t/c1,.2); o=gr('c017',[(0,.52,.62,1.75,.07,.02,0),(1,.44,.55,1.08,-.06,-.01,.2)],k); im=grabado(o)*luz(o,.45,.5,.6,.34,.95); im=bruma(im,o,t,.45,(.55,.60,.62),(50,-6),2.6,.35); return fin(im)
    u=t-c1; k=suave(u/(D-c1),.15); al,h,m=_dintel(); z=mz(.80,.70,k); x0,y0=1500-W/2/z*1.0+mz(-90,60,k),640-H/2/z; M=np.float32([[1/z,0,x0],[0,1/z,y0]]); wp=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); mm=wp(m); av=sm(.25,1.7,u); x=np.clip((av*1.25-(XX/W))/.10,0,1); vis=np.clip(x,0,1); im=textura(wp(al),wp(h)*1.,mz(-300,500,k),-420,620,f=3.6,r=1.0); im2=textura(wp(al)*(1+.8*mm[...,None]),wp(h+0)*0+cv2.GaussianBlur(wp(h),(0,0),1),mz(-300,500,k),-420,520,f=1.9,r=.8)
    gl=sm(1.5,2.6,u)*(1+.05*math.sin(t*9)+.04*math.sin(t*15.3)); a=(mm*vis)[...,None]; im=im*1.; im=im+a*gl*np.array([1.35,.74,.27],f32)*.85; b=cv2.resize(cv2.GaussianBlur(cv2.resize(mm*vis,(480,270)),(0,0),14),(W,H))[...,None]; return fin(im+b*gl*np.array([.62,.29,.08],f32)*.75)
@plano
def H03f(t,D): # bosque cerrado y húmedo; tras el ladrido, la cámara se queda quieta escuchando
    s=min(t,5.6)+max(0,t-5.6)*.12; k=suave(s/5.9,.2); o=gr('f042',[(0,.36,.50,1.24,.07,0,0),(1,.60,.55,1.52,-.07,.015,.30)],k); im=noche(o.im,(.62,.80,.84),.62,1.35)*luz(o,.5+.1*k,.36,.52,.35,1.1,(.9,1.,1.05)); return fin(bruma(im,o,t,.55,(.20,.27,.30),(26,-3),2.6,.28))
