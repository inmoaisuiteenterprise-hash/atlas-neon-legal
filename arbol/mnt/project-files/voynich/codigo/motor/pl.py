"""pl.py: piezas comunes de los planos (páginas, escenas de Cycles, sombras, plumas, llamas, humo, escritura)"""
import sys,os,json,math,functools,cv2,numpy as np
sys.path[:0]=['/tmp/m/mo',os.path.dirname(os.path.abspath(__file__))]
import voy; from voy import *; import capa,velita
os.makedirs('/tmp/m/usos',exist_ok=True)
Y=lambda n:'/tmp/voy/yale/%03d.jpg'%n; TX='/tmp/voy/tx/'; IA='/tmp/w/ia/'
TL={r['id']:r for r in json.load(open('/tmp/m/tl.json'))}; PAL=json.load(open('/tmp/m/pal.json')); P={}
def tw(id,frag,fin=False): # segundo del plano en que se dice ese fragmento
    x=TL[id]['txt']; i=x.index(frag)+(len(frag) if fin else 0); A=PAL[id]['A']; return PAL[id]['d']+float(np.interp(i,[a for a,_ in A],[b for _,b in A]))
def plano(id):
    def d(f): P[id]=f; return f
    return d
S=lambda a,b,t:float(sm(a,b,t))
mix=lambda a,b,k:a if k<=0 else b if k>=1 else a*(1-k)+b*k
def cortes(t,L,d=.5): # L=[(t0,fn(t))]: fundidos cortos entre tomas dentro de una frase
    im=None
    for i,(a,f) in enumerate(L):
        z=L[i+1][0]+d/2 if i+1<len(L) else 1e9
        if t>=z or (i and t<a-d/2): continue
        k=1 if i==0 else S(a-d/2,a+d/2,t); im=f(t) if im is None else mix(im,f(t),k)
    return im
# ---------- páginas
@functools.lru_cache(24)
def tex(f): return cv2.imread(f if '/' in f else TX+f,0 if f.endswith(('_i.png','_d.png')) else 1)
def lee(f,x,y,near=False,borde=0): a=tex(f); w=a.shape[1]; return cv2.remap(a,(x*w-.5).astype(f32),(y*w-.5).astype(f32),0 if near else 1,borderMode=cv2.BORDER_CONSTANT,borderValue=borde)
def hoja2(p,c,mueve=None,queda=None): # página con la tinta suelta: mueve(o)->dx,dy; queda(o)->0..1
    o=Vista(); x,y,t,R=corta(c,p); o.c=c; o.x,o.y,o.t=up(x),up(y),up(t); e=c['d']/(c['fo'])*p.w; o.e=e; o.p=p; a=muestra(p,'lim',o.x,o.y,e,1).astype(f32)/255
    dx,dy=mueve(o) if mueve else (0,0); X,Y_=(o.x+dx).astype(f32),(o.y+dy).astype(f32); o.ink=muestra(p,'ink',X,Y_,e).astype(f32)/255; q=muestra(p,'rgb',X,Y_,e).astype(f32)/255; k=np.clip(o.ink*3.,0,1); k=np.maximum(k*.999,B(k,1.))
    if queda is not None: k=k*queda(o)
    a=a*(1-k[...,None])+q*k[...,None]; o.alb=np.clip(a,0,1)**LIN; bo=np.minimum(np.minimum(o.x,1-o.x),np.minimum(o.y,p.asp-o.y)); o.m=np.clip(bo*p.w/max(e,1)+.5,0,1); n=muestra(p,'n',o.x,o.y,max(e,1.))
    if p.z is not None: k=256; n=n+np.dstack([-cv2.remap(g,o.x*k,o.y*k,1,borderMode=cv2.BORDER_REPLICATE) for g in _gz(p)])
    o.n=n; o.bo=bo; return o
def _gz(p):
    if not hasattr(p,'gz'): p.gz=[cv2.Sobel(p.z,5,*d,ksize=3)/8*256 for d in ((1,0),(0,1))]
    return p.gz
def cam(K,k,t=0.,s=0.,fo=1.7): # claves (k,u,v,ancho,inc,gi,rol) + respiración de mano
    q=ruta(K,k); u,v,an,inc,gi,rol=(q+[0,0,0])[:6]; return camara(u+an*.004*math.sin(t*.61+s),v+an*.003*math.sin(t*.47+s*2),an,inc+.006*math.sin(t*.39+s),gi+.008*math.sin(t*.31+s),rol+.003*math.sin(t*.43+s),fo)
def pagina(pg,t,D,K,L,fz=1.,col=(1.,.62,.31),amb=(.010,.015,.025),exp=1.,ap=1.,tinta=None,mueve=None,queda=None,capas=None,glow=None,som=None,r=None,pol=.35,rel=1.,tinte=None,foco=None,sat=1.,e=.12,crudo=False,plano_=False,s=0.):
    """toma sobre una página. K cámara, L luz (k,x,y,z); capas(o)->[(alfa,color)] tinta añadida; glow(o)->luz añadida (lineal); som(o)->0..1 sombra"""
    k=suave(t/D,e); c=cam(K,k,t,s); p=pag(pg if '/' in pg else '/tmp/voy/pg/%s.jpg'%pg,rel,plano_)
    o=hoja2(p,c,mueve,queda) if (mueve or queda) else hoja(p,c,tinta)
    if capas:
        for a,co in capas(o): o.alb=o.alb*(1-a[...,None])+np.array(co,f32)**LIN*a[...,None]
    if tinte is not None:
        for a,co in tinte(o): z=(np.clip(o.ink*2.6,0,1)*a)[...,None]; o.alb=o.alb*(1-z)+np.array(co,f32)**LIN*z # tinta que cambia de color
    l=ruta(L,k); l=(l[0]+vela(t,s)*.6,l[1]+vela(t*.8,s+2)*.5,l[2]); f=fz*(1+.05*math.sin(t*1.1+s)+.03*math.sin(t*2.3)); f=f*ruta([(q[0],q[4]) for q in L],k)[0] if len(L[0])>4 else f
    im=ilumina(o,l,f,col,(0,0,0),r)
    if som is not None: im=im*(1-som(o)[...,None])
    im=im+o.alb*np.array(amb,f32)*o.m[...,None]
    if glow is not None: im=im+glow(o)
    im=enfoca(im,o,foco,ap); 
    if pol: im=im+motas(t+s*7,40,2+int(s),(.45,.4),.55,.10*pol*f)
    return (im,o) if crudo else revela(im,exp,1.,.10,sat)
def caja(o,x0,y0,x1,y1,s=.004): return sm(x0-s,x0+s,o.x)*sm(-x1-s,-x1+s,-o.x)*sm(y0-s,y0+s,o.y)*sm(-y1-s,-y1+s,-o.y)
def foco_(o,x,y,r,b=.5): d=np.hypot(o.x-x,o.y-y)/r; return 1-sm(1-b,1+b,d)
ROJO=(1.,.10,.035); ORO=(1.,.50,.14); VIO=(.42,.16,1.); FRIO=(.45,.65,1.)
def brilla(o,m,col=ORO,f=1.): k=np.clip(o.ink*2.4,0,1)*m; h=cv2.resize(B(cv2.resize(k,(W//4,H//4),interpolation=cv2.INTER_AREA),5),(W,H)); return (k*.9+h*.55)[...,None]*np.array(col,f32)*f
# ---------- sombras que se inclinan sobre la hoja
def _cap(x,y,a,b,ra,rb): # distancia a un dedo
    ax,ay=a; dx,dy=b[0]-ax,b[1]-ay; h=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1); return np.hypot(x-ax-h*dx,y-ay-h*dy)-(ra+(rb-ra)*h)
def cabeza(o,x,y,s,g=0.,b=.16,op=.93): # alguien se asoma por encima del hombro
    X=(o.x[::4,::4]-x)/s; Y_=(o.y[::4,::4]-y)/s; c,q=math.cos(g),math.sin(g); X,Y_=X*c+Y_*q,-X*q+Y_*c; d=np.minimum(np.hypot(X/.78,Y_)-.46,np.minimum(_cap(X,Y_,(0,.3),(0,.75),.20,.24),np.hypot(X/1.55,(Y_-1.62))-.86)); return up(1-sm(-b,b,d))*op
def mano(o,x,y,g,s,abre=1.,t=0.,b=.05,op=.95): # mano de dedos largos que avanza sobre la página
    X=(o.x[::4,::4]-x)/s; Y_=(o.y[::4,::4]-y)/s; c,q=math.cos(g),math.sin(g); X,Y_=X*c+Y_*q,-X*q+Y_*c; d=_cap(X,Y_,(-1.6,.1),(-.35,.02),.16,.20); d=np.minimum(d,np.hypot((X+.12)/1.25,Y_)-.26)
    for i,(a0,l,yy) in enumerate(((-.62,.62,-.20),(-.20,.98,-.17),(.02,1.08,-.04),(.20,1.0,.09),(.44,.80,.21))):
        a=a0*abre+.05*math.sin(t*.9+i*1.3); u=.20 if i else .02; k1=(u+l*.52*math.cos(a),yy+l*.52*math.sin(a)); a2=a*.55+.10*math.sin(t*.7+i); k2=(k1[0]+l*.55*math.cos(a2),k1[1]+l*.55*math.sin(a2)); d=np.minimum(d,np.minimum(_cap(X,Y_,(u-.1,yy),k1,.085,.066),_cap(X,Y_,k1,k2,.064,.030)))
    return up(1-sm(-b,b,d))*op
def pluma_s(o,x,y,g=-.95,s=.55,op=.85): # sombra de una pluma que escribe sola: nítida en la punta, blanda arriba
    X=(o.x[::2,::2]-x)/s; Y_=(o.y[::2,::2]-y)/s; c,q=math.cos(g),math.sin(g); u=X*c+Y_*q; v=-X*q+Y_*c; v=v-.10*u*u; l=np.clip(u,0,1.25); b=.004+.055*l; ca=1-sm(-b,b,np.abs(v)-(.006+.010*np.clip(l*8,0,1))); w=.13*np.clip((l-.32)/.12,0,1)**.6*np.clip(1-((l-.34)/.90),0,1)**.55; ba=(1-sm(-b*1.4,b*1.4,np.abs(v)-w))*sm(.30,.36,l); r=np.maximum(ca*sm(-.004,.004,u)*(1-sm(1.05,1.3,u)),ba*(1-sm(1.0,1.25,u)))*(1-.45*l); return cv2.resize(r.astype(f32),(W,H),interpolation=1)*op
# ---------- papeles escritos
@functools.lru_cache(16)
def cajas(n): return json.load(open(TX+n+'.json'))
def escrito(n,T,t,v=.42): # queda(o): cada palabra i aparece escribiéndose desde T[i] (None = nunca) y tarda v s; si T[i]=(a,b) se borra desde b
    C=cajas(n)
    def f(o):
        d=lee(n+'_d.png',o.x,o.y,True); r=np.zeros(d.shape,f32)
        for i,(q,c) in enumerate(zip(T,C)):
            if q is None: continue
            a,b=q if isinstance(q,tuple) else (q,None); k=(t-a)/v
            if k<=0: continue
            m=d==i+1
            if not m.any(): continue
            z=(o.x[m]-c[1])/max(c[3],1e-3); g=np.clip((k*1.12-z)/.10,0,1) if k<1.05 else np.ones(z.shape,f32)
            if b is not None and t>b: z2=(t-b)/(v*1.6); rr=lee_ruido(o.x[m],o.y[m]); g=g*np.clip((rr*.75+.25*z+.06-z2)/.08+.0,0,1) if z2<1.1 else g*0
            r[m]=g
        return r
    return f
def lee_ruido(x,y,e=2600.,sem=7): n=ruido(1024,30,sem); return n[np.floor(y*e).astype(int)&1023,np.floor(x*e).astype(int)&1023]
def frase(o,txt,x,y,h,fuente='homemade-apple',lim=None,fr=None): # alfa de un texto escrito sobre la hoja; h=alto en anchos de página; fr=0..1 lo escrito
    T,w=_tx(txt,fuente); e=h/200.; X=(o.x-x)/e; Y_=(o.y-y)/e; a=cv2.remap(T,X.astype(f32),Y_.astype(f32),1,borderMode=cv2.BORDER_CONSTANT).astype(f32)/255
    if fr is not None: a=a*np.clip((fr*(w+60)-X)/26,0,1)
    return a
@functools.lru_cache(64)
def _tx(txt,fuente):
    from PIL import Image,ImageDraw,ImageFont; F=ImageFont.truetype('/tmp/voy/fu/%s.ttf'%fuente,200); w=int(F.getlength(txt))+80; im=Image.new('L',(w,420),0); ImageDraw.Draw(im).text((30,70),txt,255,F); return np.asarray(im),w
def ancho(txt,h,fuente='homemade-apple'): return _tx(txt,fuente)[1]*h/200.
# ---------- escenas de Cycles
@functools.lru_cache(4)
def luces(nom):
    import glob; return {os.path.basename(f)[len(nom)+1:-4]:np.load(f).astype(f32) for f in glob.glob(f'/tmp/m/m3/{nom}_*.npy') if not f.endswith('_z.npy')}
@functools.lru_cache(4)
def uvm(nom): return np.load(f'/tmp/m/m3u/{nom}.npy').astype(f32)
def mechas(nom): return json.load(open(f'/tmp/m/m3/{nom}_mecha.json'))
def donde_(o,x,y): # píxel de la imagen fija → pantalla
    A=o.P; d=float(o.q[min(max(int(y)+o.mg,0),o.q.shape[0]-1),min(max(int(x)+o.mg,0),o.q.shape[1]-1)]); e=A[2]*(1+A[3]*(d-A[6])); X=(x-A[0])*e+A[4]*(d-A[6]); Y_=(y-A[1])*e+A[5]*(d-A[6]); return X*A[7]+Y_*A[8]+W/2,-X*A[8]+Y_*A[7]+H/2,e
def escena(nom,t,D,K,pesos,exp=1.5,vida=1.,pinta=None,e=.12,humo=None,gam=2.1,s=0.,vi=1.,pol=.25,sat=1.,crudo=False,alto=.80):
    """K=(k,cx,cy,z,px,py,pz,rol); pesos{luz:fuerza}; vida=llama(s); pinta(U,V,n)->factor sobre el papel; humo=(i,t0): sale humo de la mecha i"""
    L=luces(nom); f=1+.035*math.sin(t*1.1+s)+.02*math.sin(t*2.7+s); a=sum(L[k]*f32(v*(f if k[0]=='v' else 1)) for k,v in pesos.items() if v>1e-4)
    if isinstance(a,int): a=np.zeros_like(next(iter(L.values())))
    if pinta is not None: q=uvm(nom); a=a*pinta(q[...,0],1-q[...,1],np.rint(q[...,2]*8).astype(int)-1)
    img=capa._aces(np.clip(a*exp,0,None),gam).astype(f32); q=(ruta(K,suave(t/D,e))+[0]*7)[:7]; cx,cy,z,px,py,pz,rol=q
    o=capa.mesa3(nom,None,cx=cx+.0012*math.sin(t*.6+s),cy=cy+.0010*math.sin(t*.45+s),z=z,px=px,py=py,pz=pz,rol=rol+.002*math.sin(t*.4+s),img=img); im=o.im; h,w=img.shape[:2]
    M=mechas(nom); V=vida if isinstance(vida,(list,tuple)) else [vida]*len(M); velita.T[0]=t+s
    for (x,y,al,_),v in zip(M,V):
        if v>.01: velita.BASE['zz']=(x*w,y*h,al*h*alto); velita.VIDA[0]=v; im=velita.pon('zz',im,o.q,o.mg,o.P,w,h,lambda x:capa._aces(np.clip(x*1.3,0,None),gam))
    velita.VIDA[0]=1.
    if humo:
        for i,t0 in ([humo] if not isinstance(humo,list) else humo):
            if t>t0: x,y,e_=donde_(o,M[i][0]*w,M[i][1]*h); im=humea(im,t-t0,x,y,M[i][2]*h*e_)
    if pol: im=1-(1-im)*(1-np.clip(motas(t+s*3,36,4+int(s),(.45,.4),.6,.22*pol),0,1))
    if vi: im=im*(1-vi+vi*voy._vi)[...,None]
    if sat!=1: g=im.mean(2,keepdims=True); im=g+(im-g)*sat
    return (im,o) if crudo else im
def humea(im,t,x,y,h,f=.34): # hilo de humo de una mecha recién apagada
    if t<=0: return im
    al=h*(1.2+5.5*(1-math.exp(-t/1.6))); Y_=(y-hY)/h; u=np.clip(Y_/(al/h),0,1.2); n=ruido(1024,6,9); w=.05+.42*u**1.3; cx=x+h*(.30*u*np.sin(Y_*1.7-t*1.6)+.9*u*u*np.sin(Y_*.55-t*.7+1.)); r=(hX-cx)/(h*w); tex_=cv2.remap(n,np.mod(hX*.9+t*8,1024).astype(f32),np.mod(hY*.55+t*85,1024).astype(f32),1,borderMode=cv2.BORDER_WRAP); a=np.exp(-r*r*1.4)*(Y_>-.02)*(1-u).clip(0,1)**.8*(.35+1.1*tex_)*(1.2-u)*S(0,.25,t)*math.exp(-t/4.5)*f; return im+(1-im)*up(B(a.astype(f32),1.6))[...,None]*np.array([.62,.66,.74],f32)
def negro(): return np.zeros((H,W,3),f32)
def tinta_papel(a,col=(.09,.05,.03)): return 1-a[...,None]*(1-np.array(col,f32)) # factor para pinta()
def doc_uv(n,U,V,q=None): # alfa de un papel escrito visto en una escena; q: máscara por palabra (tabla por índice)
    a=tex(n+'_i.png'); h,w=a.shape; x=(U*w).astype(f32); y=(V*h).astype(f32); r=cv2.remap(a,x,y,1).astype(f32)/255
    if q is not None: d=cv2.remap(tex(n+'_d.png'),x,y,0); r=r*q(d,U,V)
    return r
def grietas(x,y,esc,sem=1,gr=.05): # red de grietas (Voronoi con bordes): 1 en la grieta
    X=x*esc+.35*(ruido(1024,8,3)[np.floor(y*esc*40).astype(int)&1023,np.floor(x*esc*40).astype(int)&1023]-.5); Y_=y*esc; ix=np.floor(X).astype(np.int64); iy=np.floor(Y_).astype(np.int64); a=np.full(X.shape,9.,f32); b=a.copy()
    for i in (-1,0,1):
        for j in (-1,0,1):
            cx,cy=ix+i,iy+j; h=(cx*374761393+cy*668265263+sem*69069)&0x7fffffff; h=((h^(h>>13))*1274126177)&0x7fffffff; px=cx+((h&1023)/1023.); py=cy+(((h>>10)&1023)/1023.); d=np.hypot(X-px,Y_-py).astype(f32); m=d<a; b=np.where(m,a,np.minimum(b,d)); a=np.where(m,d,a)
    return b-a

def focos(o,L,osc=.86): # sombra general con claros: L=[(x,y,r,fuerza)]
    q=np.zeros((H//4,W//4),f32); x,y=o.x[::4,::4],o.y[::4,::4]
    for X,Y0,r,f in L:
        if f>.003: q=q+(1-sm(.25,1.25,np.hypot((x-X)/r,(y-Y0)/(r*.72))))*f
    return up(1-np.clip(q,0,1))*osc
R194=[.04,.065,.09,.115,.142,.166,.191,.219,.248,.273,.296,.322,.344,.368,.39,.419,.437,.459,.48,.503,.529,.553,.575,.602,.622,.646,.674,.698,.723,.753,.777,.81,.836,.86,.882,.912,.938,.963,.991,1.015,1.038,1.062,1.09,1.119]
def fila(o,R=R194,dy=0.): m=(np.array(R[:-1])+np.array(R[1:]))/2+dy; return np.searchsorted(m,o.y) # nº de renglón
def escribe(o,n,x0,x1,R=R194,b=.012,dy=0.): # n renglones escritos (con decimales): la tinta aparece de izquierda a derecha
    f=fila(o,R,dy); k=(n-f)*(x1-x0+b*2)+x0-b; return np.clip((k-o.x)/b,0,1)
def punta(n,x0,x1,R=R194): i=min(int(n),len(R)-1); return x0+(n-int(n))*(x1-x0),R[i]
def baja(o,y,b=.12): return sm(y-b,y+b,o.y) # sombra que cubre por debajo de y

def busto(o,x,y,s,b=.035,op=.95): # silueta sobria de alguien que mira: cabeza, cuello y hombros fundidos
    X=(o.x[::4,::4]-x)/s; Y_=(o.y[::4,::4]-y)/s; sm_=lambda a,c,k:np.minimum(a,c)-np.maximum(k-np.abs(a-c),0)**2/(4*k); d=(np.hypot(X/.80,Y_)-.30); d=sm_(d,np.hypot(X/.66,(Y_-.16))-.25,.12); d=sm_(d,_cap(X,Y_,(0,.3),(0,.56),.150,.18),.10); d=sm_(d,np.maximum(np.hypot(X/1.40,Y_-1.06)-.56,-(Y_-.36)),.20); d=np.where(Y_>1.05,np.minimum(d,np.abs(X)-.784),d); return up((1-sm(-b,b,d)).astype(f32))*op
