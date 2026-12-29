# dunlib.py: ayudas del Dundonald. Vuelos con mar vivo y figuras puestas a su distancia real sobre el agua o la tierra
from util import *; import capa; from vuelos import *; from cap01 import aire,ft; import vuelos
from cap08 import desen,quema; from cap08 import M3 as _M3
from capa import up
ft=functools.lru_cache(32)(lambda n,s: ImageFont.truetype(n if '/' in n else '/tmp/out/f/'+n,s))
P={}; SP='/tmp/m/dun/sp/'; ND_,NI_='/tmp/out/f/NewsreaderDisplay-Medium.ttf','/tmp/out/f/NewsreaderDisplay-Italic.ttf'
def plano(f): P[f.__name__]=f; return f
@functools.lru_cache(1)
def _h5(): return np.load('/tmp/m/rel/h5.npy',mmap_mode='r')
def alt(x,y): u,v=(x-5000)/5,(y-4800)/5; i,j=int(u),int(v); a,b=u-i,v-j; h=_h5(); return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
@functools.lru_cache(6)
def spr(n): a=np.load(SP+n+'.npy').astype(f32); return a
def donde_(c,x,y,z): q=[x-c[0],y-c[1],z-c[2]]; w=sum(q[i]*c[9+i] for i in range(3)); return c[13]+sum(q[i]*c[3+i] for i in range(3))/w*c[12],c[14]-sum(q[i]*c[6+i] for i in range(3))/w*c[12],w
def pega(im,d,c,n,pos,ancho,zc=0.,rol=0.,exp=1.,agua=None,t=0.,bru=0.,col=(.52,.57,.62),esp=False,gam=1.9,tin=(1,1,1),refl=.38,a_=1.): # n: sprite o matriz lineal; pos: base en metros; zc: altura del centro de la imagen sobre la base; agua: fracción de la imagen donde está la línea de flotación
    a=spr(n) if isinstance(n,str) else n; u,v,w=donde_(c,pos[0],pos[1],pos[2]+zc)
    if w<1: return im
    e=ancho*c[12]/w/a.shape[1]; hh,ww=a.shape[:2]
    if e<.5: a=cv2.resize(a,None,fx=max(e*1.0,2/ww)*1.6,fy=max(e*1.0,2/ww)*1.6,interpolation=cv2.INTER_AREA); e=ancho*c[12]/w/a.shape[1]; hh,ww=a.shape[:2]
    def planta(a,flip=1.,vy=v,ro=rol): M=np.float32([[e*math.cos(ro)*(-1 if esp else 1),-e*math.sin(ro)*flip,0],[e*math.sin(ro)*(-1 if esp else 1),e*math.cos(ro)*flip,0]]); M[:,2]=[u,vy]-M[:,:2]@np.array([ww/2,hh/2]); return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
    o=planta(a); al=o[...,3]*a_; rgb=o[...,:3]/np.maximum(o[...,3:],1e-3)*exp*np.array(tin,f32); rgb=_ac(rgb,gam)*(1-bru)+np.array(col,f32)*bru; vis=1.
    if d is not None: vis=np.clip((d-(w-max(2.,ancho*.6)))/1.5+1,0,1)
    if agua is not None:
        y0=v+(agua-.5)*hh*e; esc=c[12]/w; on=(.10*np.sin(XX/esc*2.1+t*1.9)+.07*np.sin(XX/esc*5.3-t*2.7+1)+.05*np.sin(XX/esc*11+t*3.3))*esc*.8; lin=y0+on+(XX-u)*math.tan(rol)*.6
        r=planta(a,-1.,2*y0-v,-rol); rp=(np.sin(YY/max(2.,esc*.09)+t*4+np.sin(XX/esc*3)*1.5)*esc*.05*np.clip((YY-y0)/esc,0,2)).astype(f32); r=cv2.remap(r,XX+rp,YY,cv2.INTER_LINEAR); r=cv2.GaussianBlur(r,(0,0),max(.6,esc*.05),sigmaY=max(.6,esc*.10)); ra=np.clip(r[...,3],0,1)*refl*np.clip((YY-lin)/3+.5,0,1)*np.clip(1-(YY-y0)/(hh*e*.7),0,1); rc=_ac(r[...,:3]/np.maximum(r[...,3:],1e-3)*exp*.5,gam)*(1-bru)+np.array(col,f32)*bru; im=im*(1-(ra*vis)[...,None])+rc*(ra*vis)[...,None]
        al=al*np.clip((lin-YY)/2+.5,0,1)
        # espuma pegada al casco
        x0,x1=np.nonzero(a[int(agua*hh)-3:int(agua*hh)+3,:,3].max(0)>.4)[0][[0,-1]] if (a[int(agua*hh)-3:int(agua*hh)+3,:,3]>.4).any() else (ww*.3,ww*.7); an=(x1-x0)*e/2; xc=u+((x0+x1)/2-ww/2)*e*(-1 if esp else 1); q=np.exp(-((XX-xc)/(an*1.12))**6)*np.exp(-((YY-lin)/(esc*.10+.8))**2); nz=cv2.remap(ruido(1024,24,9),np.mod(XX/esc*90+t*40,1024).astype(f32),np.mod(YY/esc*260-t*25,1024).astype(f32),1,borderMode=cv2.BORDER_WRAP); fo=q*sm(.42,.62,nz)*.8*(1-bru)
    al=(al*vis)[...,None]; im=im*(1-al)+rgb*al
    if agua is not None: im=im*(1-(fo*vis)[...,None])+np.array([.74,.78,.80],f32)*float(np.clip(im.mean()*2.2,.15,1))*(fo*vis)[...,None]
    return im
def _ac(x,g): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/g)
def balanceo(t,s=0.,a=1.): return a*(.05*math.sin(t*1.25+s)+.025*math.sin(t*2.3+s*2)),a*(.22*math.sin(t*1.1+s+1)+.10*math.sin(t*2.6+s)) # giro y subida
def bote_en(im,d,c,x,y,t,tipo='proa',s=0.,ancho=6.4,**k): r,z=balanceo(t,s); return pega(im,d,c,'vela_'+tipo,(x,y,z),ancho,1.55,r,agua=.5+1.55/5.82-.015,t=t,**k)
def lona_en(im,d,c,x,y,t,vis='a',s=0.,ritmo=.55,**k): r,z=balanceo(t,s,.8); i=int(t*ritmo*8)%8; n='remo_%s%d'%(vis,i); n=n if os.path.exists(SP+n+'.npy') else 'remo_%s0'%vis; return pega(im,d,c,n,(x,y,z*.7),4.0,.45,r,agua=.5+.45/3.1+.02,t=t,**k)
def mar(n,k,t,**g): im,d,c=aire(n,k,t,prof=True,**g); return im,d,c
def M(nom,pe,k,A,B,**g): return _M3(nom,pe,k,A,B,**g)
def fot(n,K,k,sat=.35,con=1.16,exp=.9,**g): return gr('/tmp/m/dun/fo/%s.jpg'%n,K,k)
def cli(n,t,a=0.,sat=.45,con=1.15,exp=.8,z=1.04,cx=.5,cy=.5,dx=0,dy=0,vel=1.,**g): return grada(zoom(Clip(n,a)(t*vel),z,cx,cy,0,dx,dy),sat,con,exp,**g)
def F_(n,K,k,sat=.30,con=1.12,exp=.95,vi=.85,**g): o=fot(n,K,k); return fin(grada(o.im,sat,con,exp,**g),vi),o
@functools.lru_cache(8)
def _tx(txt,font,tam=400): f=ft(font,tam); b=f.getbbox(txt); im=Image.new('L',(b[2]-b[0]+80,b[3]-b[1]+80)); ImageDraw.Draw(im).text((40-b[0],40-b[1]),txt,255,f); return np.asarray(im,f32)/255
def rotulo(im,d,c,txt,pos,alto,a=1.,col=(.93,.92,.88),font=ND_,bru=0.): # letras grandes de pie en el lugar real que nombran; lo que está delante las tapa
    m=_tx(txt,font); u,v,w=donde_(c,*pos); e=alto*c[12]/w/(m.shape[0]-80)
    if w<1 or a<=0: return im
    if e<.5: m=cv2.resize(m,None,fx=e*1.6,fy=e*1.6,interpolation=cv2.INTER_AREA); e=1/1.6
    q=cv2.warpAffine(m,np.float32([[e,0,u-e*m.shape[1]/2],[0,e,v-e*m.shape[0]+40*alto*c[12]/w/400]]),(W,H),flags=cv2.INTER_LINEAR); vis=np.clip((d-w)/30+.5,0,1) if d is not None else 1.; so=cv2.GaussianBlur(q,(0,0),14); al=q*vis*a; im=im*(1-.35*np.clip(so*vis*a,0,1))[...,None]; return im*(1-al[...,None])+np.array(col,f32)*(1-bru)*al[...,None]
@functools.lru_cache(1)
def _carta(): return cv2.imread('/tmp/m/dun/carta.png')[...,::-1]
LO0,LO1=143.,188.; _my=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2))); K_=4800/(LO1-LO0); Y0_=_my(-29.5)
def PC(lo,la): return ((lo-LO0)*K_,(Y0_-_my(la))*K_)
def carta(K,k,capa=None,lx=.45,ly=.4,am=.42,fz=.62,r=.95): # K: (k, x, y, ancho visible en px de carta, inclinación, giro); capa(img recortada) no: capa = máscara a tamaño completo ya dibujada
    a=_carta() if capa is None else capa; x,y,an,inc,gi=ruta(K)(k); fo=1.9*W; d=an/W*fo; ci,si=math.cos(inc),math.sin(inc); cg,sg=math.cos(gi),math.sin(gi); P=[]
    for u,v in ((0,0),(W,0),(W,H),(0,H)): # rayo de cada esquina con el plano de la mesa
        dx,dy=(u-W/2)/fo,(v-H/2)/fo; t=d/(1-0*dx)*ci/(ci-dy*si*-1) if False else d/(1+dy*math.tan(inc)*1.0); X=dx*t; Y=dy*t/ci; P.append((x+X*cg-Y*sg,y+X*sg+Y*cg))
    M=cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(W,0),(W,H),(0,H)])); e=an/W; b=a
    if e>1.35: q=1/e*1.1; b=cv2.resize(a,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); M=M@np.diag([1/q,1/q,1])
    im=cv2.warpPerspective(b,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(f32)/255; dx=(hX/W-lx)*1.78; dy=hY/H-ly; q=up((am+fz*np.exp(-(dx*dx+dy*dy)/(r*r))).astype(f32))[...,None]*np.array([1.04,.93,.76],f32); return np.clip(im*q,0,1)
def traza(P,q,gro=16,col=(168,44,34)): # ruta que avanza por la carta: tinta roja con peso variable
    b=_carta().copy(); P=np.array(P,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.linspace(0,L[-1]*q,max(2,int(L[-1]*q/6))); x,y=np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1]); m=np.zeros(b.shape[:2],np.uint8); cv2.polylines(m,[np.int32(np.stack([x,y],1)*8)],False,255,gro,cv2.LINE_AA,3); x0,y0,x1,y1=[int(v) for v in (x.min()-60,y.min()-60,x.max()+60,y.max()+60)]; x0,y0=max(0,x0),max(0,y0); g=cv2.GaussianBlur(m[y0:y1,x0:x1],(0,0),1.6).astype(f32)[...,None]/255*.9; b[y0:y1,x0:x1]=b[y0:y1,x0:x1]*(1-g)+np.array(col,f32)*g*(.55+.45*b[y0:y1,x0:x1]/255.); return b,(x[-1],y[-1])
def aves(im,t,n=14,sem=3,x0=.5,y0=.35,ab=.7,esc=1.,vel=.02,col=.06,a=1.): # aves marinas lejanas: planean y aletean a ratos
    r=np.random.default_rng(sem); c=np.zeros((H,W),np.uint8)
    for q in r.uniform(0,1,(n,7)):
        z=.35+.9*q[0]**2; x=(x0+(q[1]-.5)*ab+vel*(.6+z)*t*(1 if q[5]>.25 else -1)+.012*math.sin(t*.7+q[2]*9))*W; y=(y0+(q[3]-.5)*ab*.45+.010*math.sin(t*.9+q[4]*9))*H; s=26*z*esc; al=.10+.34*max(0,math.sin(t*(5+2*q[6])+q[2]*9))*(math.sin(t*.6+q[4]*7)>.1); ro=.22*math.sin(t*.8+q[2]*7); P=[]
        for u in np.linspace(-1,1,13): h=-abs(u)**.8*al*(1-.75*max(0,abs(u)-.45)/.55*1.3)+.10*max(0,abs(u)-.5); P.append((x+s*(u*math.cos(ro)-h*math.sin(ro)),y+s*(u*math.sin(ro)+h*math.cos(ro))))
        P=np.array(P); w=.055*s*(1-np.abs(np.linspace(-1,1,13))**2.2)+.25; pol=np.r_[P-np.c_[0*w,w],(P+np.c_[0*w,w])[::-1]]; cv2.fillPoly(c,[np.int32(pol*8)],int(255*min(1,.45+.6*z)),cv2.LINE_AA,3)
    m=cv2.GaussianBlur(c,(0,0),.7).astype(f32)[...,None]/255*a; return im*(1-m)+np.array([col,col*1.1,col*1.25],f32)*m
def negro(im,k): return im*(1-k)
def dos(t,D,x,A,B,f=.35): # dos tomas dentro de una frase, con encadenado corto
    T=D*x
    if t<T-f/2: return A(t,T)
    if t>T+f/2: return B(t-T,D-T)
    k=ease((t-T+f/2)/f); return A(t,T)*(1-k)+B(max(0,t-T),D-T)*k
def nieb(im,d,t,q,cerca=25.,lejos=900.,col=(.60,.63,.64),sem=7,techo=None): # niebla por distancia, en bancos que pasan; q 0..1.3 densidad
    if q<=.005: return im
    n=niebla2(t,3.0,sem,85,8); f=1-np.exp(-np.maximum(0,d-cerca)/lejos*3.2*(.35+1.3*n)*q); a=np.clip(f*min(1.,.35+q)+.10*q*n,0,.985)[...,None]; c=np.array(col,f32)*(.88+.22*n[...,None]); return im*(1-a)+c*a
def col_fuego(T): x=np.clip(T,0,1.2)[...,None]; return np.concatenate([1.5*np.clip(x*1.9,0,1)**1.7,1.15*np.clip((x-.16)*1.35,0,1)**1.6,.62*np.clip((x-.48)*1.7,0,1)**2.],-1).astype(f32)
_hg={}
def llama_px(im,x,y,alto,t,n=5,ancho=1.0,sem=1,viento=0.,fz=1.,suelo=True,luzr=1.): # hoguera de llamas simuladas con el pie en (x,y) de pantalla; alto en píxeles
    if 'O' not in _hg: _hg['O']=np.load('/tmp/m/rel/hogueras.npy',mmap_mode='r')
    O=_hg['O']; NF=O.shape[1]; r=np.random.default_rng(sem); S=np.zeros((H,W),f32)
    for i in range(n):
        k=(i*5+sem)%12; f=(t*30*r.uniform(.85,1.05)+r.uniform(0,NF))%(NF-31); j=int(f); q=lambda j:O[k,j].astype(f32); a=q(j)*(1-f+j)+q(j+1)*(f-j)
        if f<30: a=a*(f/30)+q(NF-31+j)*(1-f/30)
        c=1-abs(i-(n-1)/2)/max(1,n/2); e=alto/165*(.55+.6*c)*r.uniform(.9,1.1); ox=(i-(n-1)/2)/max(1,n-1)*alto*ancho*.55; M=np.float32([[e*(1 if i%2 else -1),-viento*e,0],[0,e,0]]); M[:,2]=np.array([x+ox,y])-M[:,:2]@np.array([64.,184.]); w_=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),max(.5,.6/e)) if e<1 else a,M,(W,H),flags=cv2.INTER_CUBIC)/255; S=np.maximum(S,w_)+.35*np.minimum(S,w_)
    F=col_fuego(S*1.15)*fz; g=up(cv2.GaussianBlur(cv2.resize(F,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),max(3,alto*.10))); fl=1+.10*math.sin(t*9.1)+.07*math.sin(t*15.3+1); o=im
    if suelo: R=up(np.exp(-((hX-x)**2+((hY-y)*2.4)**2)/(alto*1.5)**2).astype(f32))[...,None]*luzr*fl; o=im*(1+R*np.array([2.6,1.25,.45],f32))+R*np.array([.10,.040,.008],f32)
    return o*(1-np.clip(F.max(2,keepdims=True),0,1)*.85)+F+g*.55*fl
def fuego_en(im,d,c,pos,alto,t,**k): u,v,w=donde_(c,*pos); return llama_px(im,u,v,alto*c[12]/w,t,**k) if w>1 else im
def hoguera_en(im,d,c,pos,alto,t,luzr=.5,op=1.): # fuego de verdad (metraje) puesto a su tamaño en un punto del terreno
    u,v,w=donde_(c,*pos)
    if w<1: return im
    e=alto*c[12]/w/560; q=cli('v065_1',t,1.,sat=1,con=1,exp=1,z=1.0)[180:780,740:1330].astype(f32); hh,ww=q.shape[:2]; y,x=np.mgrid[0:hh,0:ww].astype(f32); m=np.exp(-(((x-ww*.5)/(ww*.44))**2)**3)*np.exp(-(((y-hh*.52)/(hh*.46))**2)**3); g=sm(.42,.80,q[...,0]*.7+q[...,1]*.3)*m; q=np.dstack([q*g[...,None],g]); s=max(1.,.5/e) if e<1 else 1.
    if e<.7: q=cv2.resize(q,None,fx=e*1.4,fy=e*1.4,interpolation=cv2.INTER_AREA); e=1/1.4
    hh,ww=q.shape[:2]; o=cv2.warpAffine(q,np.float32([[e,0,u-e*ww/2],[0,e,v-e*hh*.93]]),(W,H),flags=cv2.INTER_LINEAR); r=alto*c[12]/w; hal=np.exp(-(((XX-u)/(r*1.5))**2+((YY-v+r*.25)/(r*.8))**2))[...,None]*luzr*(.85+.15*math.sin(t*11)*math.sin(t*7.3)); im=im*(1+hal*np.array([1.5,.62,.18],f32))+hal*np.array([.10,.035,.008],f32); a=np.clip(o[...,3:]*op,0,1); return im*(1-a)+o[...,:3]*op
import jiron as JR
def humo_en(im,d,c,pos,alto,viento,an,t,op=.9,col=(.62,.62,.62),sem=3,vel=60): # humo espeso de leña verde, en capas de fluido simulado, que nace en un punto real; alto y viento en metros
    u,v,w=donde_(c,*pos); m=c[12]/w; ver=np.clip((d-w*.97)/20+.5,0,1).astype(f32)[...,None]; L=math.hypot(alto,viento)*m
    if L<4: return im
    e=L/470.; an_=math.degrees(math.atan2(alto,abs(viento)))+8; k=np.array(col,f32)/.62; n=(t*30*vel/60*.8)%330; f=lambda q:JR.columna(q,u if viento>=0 else W-u,v,n,e,an_,op,tuple(np.minimum(1,.88*k)),tuple(.44*k))
    o=f(im) if viento>=0 else f(np.ascontiguousarray(im[:,::-1]))[:,::-1]; return im*(1-ver)+o*ver
def texto(im,s,x,y,tam,a=1.,font=ND_,col=(.95,.94,.90),so=.55): # rótulo de pantalla, grande, con sombra suave
    m=_tx(s,font); e=tam/400; q=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),.5/e) if e<.6 else m,np.float32([[e,0,x-e*m.shape[1]/2],[0,e,y-e*m.shape[0]/2]]),(W,H),flags=cv2.INTER_AREA)*a; im=im*(1-so*np.clip(cv2.GaussianBlur(q,(0,0),18)*1.6,0,1))[...,None]; return im*(1-q[...,None])+np.array(col,f32)*q[...,None]

def entre(a,b,g): # paso intermedio entre dos imágenes de un movimiento: se siguen los puntos en vez de fundirlas (sin dobles contornos)
    if g<.02: return a
    if g>.98: return b
    f=lambda x:(np.clip(cv2.resize(gris(x).astype(f32),(W//2,H//2),interpolation=cv2.INTER_AREA)*1.4,0,1)*255).astype(np.uint8); D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); A,B=f(a),f(b); ab=D_.calc(A,B,None); ba=D_.calc(B,A,None); up_=lambda q:cv2.resize(cv2.GaussianBlur(q,(0,0),3),(W,H),interpolation=cv2.INTER_LINEAR)*2
    ab,ba=up_(ab),up_(ba); wa=cv2.remap(a.astype(f32),(XX-ab[...,0]*g).astype(f32),(YY-ab[...,1]*g).astype(f32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); wb=cv2.remap(b.astype(f32),(XX-ba[...,0]*(1-g)).astype(f32),(YY-ba[...,1]*(1-g)).astype(f32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return np.clip(wa*(1-g)+wb*g,0,1)
