from util import *; import mesa as ME
from cap04 import rec
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
def etal(im,e=.95,c=1.18,s=1.,**k): return halo(grada(tono(im,**TO),e,c,s,**{**dict(som=(.0,.008,.018),tin=(1.03,1.,.95)),**k}),.7,30,.5)
@plano
def H04d(t,D): # Raynal y los dos perros, en grabados de su época
    if t<3.0: k=t/3; o=gr('c009',[(0,.60,.31,1.75,.06,0,0),(1,.64,.27,2.05,-.05,0,.12)],k); return fin(grabado(o,(.50,.60,.70),(1.,.87,.68))*luz(o,.48,.42,.42,.16,1.0))
    i=0 if t<5.3 else 1; u=(t-3)/2.3 if i==0 else (t-5.3)/(D-5.3); n=('p1','p2')[i]; o=vista(carga(D_+'perros/%s.jpg'%n),mz(.53,.47,u),mz(.50,.45,u),mz(1.02,1.16,u),mz(.07,-.06,u)*(1 if i else -1),0,.2*u); return fin(grabado(o,(.86,.78,.64),(1.,.88,.70))*luz(o,mz(.35,.6,u),.42,.62,.26,1.0))
@plano
def H04e(t,D): # la isla se queda atrás, sola, hasta casi perderse en el océano
    k=.04+.96*t/D; im=aire('h04e',k,t,gr=dict(tin=(.99,1.,1.04),exp=1.12,sat=.62)); return fin(im)
@plano
def H04f(t,D): # el libro de Raynal, con la cabaña, a la luz de una llama
    if 'r' not in _c: _c['r']=ME.foto(cv2.imread(D_+'tex/gra017.jpg'),2600,mar=300,relieve=.6)
    m,cj=_c['r']; q=ruta([(0,1750,1500,math.log(2300),34,14),(1,1500,1330,math.log(1300),42,3)]); k=suave(t/D,.15); fl=1+.05*math.sin(t*8.1)+.04*math.sin(t*13.7+1); return fin(ME.pinta(m,q(k),q(min(1,k+1/30/D)),[(mz(1000,1330,k),mz(700,1080,k),420,1500,1.75*fl)],ambiente=1.,coc_=18),.55)
@plano
def H04g(t,D): # el dibujo del bulldog se guarda entre las páginas del diario
    if 'g' not in _c:
        a=cv2.imread(D_+'tex/pag110.jpg'); a=cv2.resize(a,(2300,int(a.shape[0]*2300/a.shape[1]))); b=cv2.imread(D_+'tex/bulldog.jpg'); _c['g']=(ME.foto(a,2300,mar=320,relieve=.6),b.astype(f32)/255)
    (m,cj),b=_c['g']; s=ease((t-.9)/2.4); q=ruta([(0,1500,1600,math.log(2900),52,-10),(1,1450,1750,math.log(2500),44,6)]); k=suave(t/D,.1); c,cb=q(k),q(min(1,k+1/30/D)); L=[(700+500*k,600,420,1300,1.7)]; im=ME.pinta(m,c,cb,L,ambiente=.65,coc_=16); U,V,tt,_=ME.rayos(c); h,w=b.shape[:2]; an=.10-.16*s; ox,oy=mz(1900,1480,s),mz(3150,1640,s); es=1250/w; x=((U-ox)*math.cos(an)+(V-oy)*math.sin(an))/es+w/2; y=(-(U-ox)*math.sin(an)+(V-oy)*math.cos(an))/es+h/2; d=cv2.remap(b[...,::-1],x.astype(f32),y.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); mk=np.clip(np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))*es/2.5+.5,0,1); sh=np.exp(-np.clip(np.maximum(np.maximum(-x-18,x-w-46),np.maximum(-y-18,y-h-60)),0,None)*es/34)
    # la página de la derecha se dobla encima al final
    I=0
    for LU,LV,LZ,R,G in L: d2=(LU-U)**2+(LV-V)**2; I=I+G/(1+d2/(R*R))**1.7
    pp=1-np.exp(-1.55*(d*(I[...,None]*np.array([1.06,.97,.84],f32)+.02))); im=im*(1-.5*sh*(1-mk))[...,None]; im=im*(1-mk[...,None])+np.clip(pp,0,1)**.92*mk[...,None]; return fin(im.astype(f32),.6)
def acant(t,c,s,noche_=.95,luz=.12,**k): im,d=pinta(c,s,W=1920,H=1080,ss=1,prof=True,**{**B,'t':t,'niebla':.35,'techo':300,'noche':noche_,'luz':luz,'amb':.09,'cb':(.13,.18,.26),'olas':2.6,'bruma':1/14000,'nubes':.9,**k}); return im,d
@plano
def H05a(t,D): # un relámpago descubre la fecha en la pared del acantilado
    k=t/D; c=cam((16900+700*k,11000+300*k,95+7*math.sin(t*1.3)),(21900,13300,190),36,.03*math.sin(t*1.1)); im,d=acant(t*2,c,sol(285,20)); L=[1.15,3.35,3.62]; sb=lambda a:(lambda k:k*k*(3-2*k))(min(1.,max(0,t-a)/.17)); f=sum(p_*sb(a)*math.exp(-max(0,t-a-.17)*(2.6 if a<2 else 1.9)) for a,p_ in zip(L,(.8,.45,.55))); im=im*(3.4+4.4*f)+np.array([.03,.04,.06],f32)*(f*.35+.10); im=etal(im,.5,1.2,1.1,tin=(.95,1.,1.08))
    if 'm' not in _c: _c['m']=letra_mask('10 DE MAYO',300,2000,520)
    from fuego import enaire; g=max([sb(x)*math.exp(-max(0,t-x-.17)/y) for x,y in ((1.15,1.1),(3.35,.25),(3.62,1.6))]); im=enaire(im,d*0+1e9,c,_c['m'],(21500,13200,400),2650,min(.92,g*1.15),col=(.86,.93,1.),t=t); return rec(fin(lluvia(im,t,.30+.35*f,.30)),t)
@plano
def H05b(t,D): # pegados a los acantilados del noroeste
    k=t/D; q=S((0,20100,17300,330,21900,14600,190),(.5,20300,15300,210,21600,12700,190),(1,19700,13400,170,20900,10700,200))(k); c=cam(q[:3],q[3:],52,-.10+.16*k); im,d=acant(t*2,c,sol(300,18),.62,.75,amb=.20,niebla=.5,olas=2.2,cb=(.22,.28,.36)); return fin(lluvia(etal(im,.72,1.2,1.75,tin=(.97,1.,1.05)),t,.30,-.35))
vuelo('h05f',[(0,18700,40150,430,18850,39010,30),(.12,18900,40600,420,18900,38200,60),(.55,22500,27000,2300,20500,22500,100),(1,25200,13600,900,23500,9000,60)],46,(85,22),dict(noche=.66,luz=1.1,amb=.50,cb=(.24,.33,.46),fx=18850,fy=39010,fr=120,fi=.13,niebla=.4,techo=220,nubes=.6))
vuelo('h05g',[(0,24700,7600,1300,22300,21000,250),(1,21500,30500,1500,19000,38600,120)],50,(85,24),dict(noche=.66,luz=1.1,amb=.50,cb=(.24,.33,.46),fx=18850,fy=39010,fr=300,fi=1.0,niebla=.4,techo=220,nubes=.6))
def pantalla(c,p): # punto del mundo → pantalla
    q=[p[i]-c[i] for i in range(3)]; z=sum(q[i]*c[9+i] for i in range(3)); x=sum(q[i]*c[3+i] for i in range(3)); y=-sum(q[i]*c[6+i] for i in range(3)); return (c[13]+x/z*c[12],c[14]+y/z*c[12],z) if z>1 else (0,0,-1)
def punto(im,c,d,p,r,col,f=1.,min_=1.6): # luz lejana con halo
    x,y,z=pantalla(c,p)
    if z<0 or not(-200<x<W+200 and -200<y<H+200): return im
    if 0<=x<W and 0<=y<H and d is not None:
        L=math.sqrt(sum((p[i]-c[i])**2 for i in range(3))); w=d[max(0,int(y)-3):int(y)+2,max(0,int(x)-1):int(x)+2]
        if w.size and w.max()<L*.93-60: f*=.0
    R=max(min_,r/z*c[12]); s=int(R*14)+8; X0,X1,Y0,Y1=max(0,int(x)-s),min(W,int(x)+s),max(0,int(y)-s),min(H,int(y)+s)
    if X1<=X0 or Y1<=Y0 or f<=0: return im
    q=((XX[Y0:Y1,X0:X1]-x)**2+(YY[Y0:Y1,X0:X1]-y)**2)/(R*R); g=np.exp(-q*.7)*1.6+.34/(1+q*.35)**1.6*np.clip(1-np.sqrt(q)/13.,0,1); im[Y0:Y1,X0:X1]+=(g*f)[...,None]*np.array(col,f32); return im
AMB=(1.0,.60,.24); CASA=(18850,39010,14)
@plano
def H05f(t,D): # la ventana encendida de la casa del sur; vuelo hasta el otro extremo
    k=suave(t/D,.18); im,d,c=aire('h05f',k,t,prof=True,gr=dict(tin=(.93,1.,1.10),exp=1.12,sat=.30)); return fin(punto(im,c,None if k<.35 else d,CASA,4.5,AMB,.85+.06*math.sin(t*9),2.6))
@functools.lru_cache(1)
def _km():
    from isla import base10 as base
    h=base()[0]; a,b=np.array([23600.,9300.]),np.array([18850.,39010.]); L=[]
    for i in range(1,30): p=a+(b-a)*i/30; y,x=int(p[1]/10),int(p[0]/10); w=h[y-25:y+25,x-60:x+60]; j=np.unravel_index(np.argmax(w),w.shape); L.append((float((x-60+j[1])*10),float((y-25+j[0])*10),float(w.max())+6))
    return L
@plano
def H05g(t,D): # treinta luces, una por kilómetro, hasta la ventana de la casa
    k=suave(t/D,.12); im,d,c=aire('h05g',k,t,prof=True,gr=dict(tin=(.93,1.,1.10),exp=1.12,sat=.30)); L=_km()
    for i,p in enumerate(L):
        e=sm(i/30*2.7,i/30*2.7+.25,t)
        if e>0: im=punto(im,c,d,p,9,(.95,.72,.40),e*(.85+.9*math.exp(-max(0,t-i/30*2.7)*4)),1.5)
    im=punto(im,c,None,CASA,12,AMB,1.5*sm(2.5,2.9,t),2.6)
    from fuego import enaire # la distancia, en luz, sobre el camino de luces
    PK=(20000,36200,1250)
    if 'k' not in _c: _c['k']=letra_mask('30 KM',420,1800,620)
    a=sm(2.5,3.3,t); im=enaire(im,d*0+1e9,c,_c['k'],PK,3900,a,col=(.90,.70,.43),t=t)
    return fin(im)
