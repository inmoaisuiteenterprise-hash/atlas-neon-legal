from esp import *; from esp import _pir; from parte_03 import HA,NEG,letras; from parte_01 import ESP,CUA,cj,RO; from parte_10 import enciende
MI=lambda i:'/tmp/voy/mini/%03d.jpg'%i
K=[k for k in json.load(open(TX+'muro.json'))]; M2=[m for m in json.load(open(TX+'muro2.json')) if m[1] is not None]
AZ=(.38,.62,1.); VE=(.55,1.,.50)
F75=[(.435,.871,.457,.900),(.463,.871,.514,.900),(.522,.868,.597,.902),(.604,.868,.682,.902)]; F84=[(.312,.489,.329,.515),(.332,.486,.382,.515),(.384,.486,.447,.516),(.452,.486,.519,.516)]
@plano('M11a')
def _(t,D):
    a=tw('M11a','Y esta vez'); b=tw('M11a','Le pregunt'); y=-.05+1.55*((t-.2)/ (D-.4)) if t>.2 else -.05
    def gl(o): return np.exp(-((o.y-y)/.010)**2)[...,None]*np.array((1.,.16,.05),f32)*.55*o.m[...,None]
    def som(o): d=y-o.y; return .93*(1-np.where(d>0,np.exp(-d/.42)*.95,np.exp(-(d/.02)**2)))
    return pagina(Y(148),t,D,[(0,.50,.38,.92,-.52,-.18,.03),(1,.50,.92,.86,-.44,.12,-.01)],[(0,.50,.35,.34,1.),(1,.50,.95,.34,1.)],1.2,som=som,glow=gl,ap=.8)
@functools.lru_cache(400)
def _tapa(f): # dónde está el dibujo: lo pintado, ensanchado
    a=_pir(f)[0][...,:3]; s=cv2.resize(a,(150,int(150*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA).astype(f32); s=cv2.GaussianBlur(s,(0,0),1.); c=s.max(2)-s.min(2); h=s[...,0]-s[...,2]; m=((s[...,1]>s[...,0]*.985)|(s[...,2]>s[...,0]*.90)|((s[...,0]>s[...,1]*1.45)&(s[...,0]>90))).astype(np.uint8); m[(s.mean(2)<60)]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); d=cv2.distanceTransform(1-m,cv2.DIST_L2,3); return d
def tapa(k): # k 0..1: una mancha negra se traga el dibujo
    def f(a,g=[None]): return a
    return f
def con_tapa(f,k):
    d=_tapa(f)
    def g(a):
        h,w=a.shape[:2]; z=cv2.resize(d,(w,h)); n=cv2.resize(ruido(1024,24,5),(w,h)); m=np.clip((k*15-2-z+(n-.5)*8)*.6,0,1)[...,None]; return np.dstack([(a[...,:3]*(1-m*.985)).astype(np.uint8),a[...,3]])
    return dict(f=f,pinta=g)
@plano('M11b')
def _(t,D):
    a=tw('M11b','En las demás'); b=tw('M11b','Y le pregunt'); L=[(64,-1.05,0,2.3),(148,0,.02,2.),(76,1.05,0,2.3),(146,-2.05,.05,3.),(30,2.05,.0,3.),(153,-1.7,-.9,4.2),(79,.4,-1.2,4.4),(142,1.9,1.1,4.6),(66,-.6,1.3,4.6)]; H=[]
    for i,(n,x,y,z) in enumerate(L):
        k=S(a+.3+.18*i,a+1.8+.18*i,t); f=MI(n) if z>2.9 else Y(n); H.append(dict(**con_tapa(f,k),p=(x,y+.02*math.sin(t*.7+i),z),h=1.45,r=(0,-.20*x/1.05*(1 if z<2.9 else 1.4),.02*(-1)**i),b=1.05))
    return vuelo(t,H,(-.45+.9*t/D,-.05,-.55+.45*t/D+.35*S(b,D,t)),(-.1+.2*t/D,.02,2.1),(-.4+.8*t/D,-.45,.6),1.5,fo=1.5,alc=2.1)
def muro(t,H_,luz,ojo,mir,R_=5.2,cols=21,fz=1.,**q): # pared curva de páginas
    H=[]
    for j,(n,b,co) in enumerate(H_):
        c,f=j%cols,j//cols; an=(c-(cols-1)/2)*.150; H.append(dict(f=MI(n),p=(R_*math.sin(an),(f-(len(H_)//cols-1)/2)*.80,R_*math.cos(an)),h=.72,r=(0,an,0),b=b,t=co))
    return vuelo(t,H,ojo,mir,luz,fz,niebla=.02,**q)
@plano('M11c')
def _(t,D):
    a=.1; z=tw('M11c','No falló')-.15; k=np.clip((t-a)/(z-a),0,1)**1.3; n=int(round(147*k)); r=np.random.default_rng(7); o=np.argsort(r.permutation(147)); H=[]
    for j,q in enumerate(K): e=np.clip(k*147-o[j]+.5,0,1); fl=math.exp(-max(k*147-o[j],0)/14.)*e; c=(.80,1.,.62) if q[2]=='H' else AZ; H.append((q[1],.12+1.0*e+.8*fl,tuple(1+(x-1)*(.35+.5*fl)*e for x in c)))
    im=muro(t,H,(0,0,2.2),(.4-.4*ease(t/D),.05,3.4-4.0*ease(t/D)),(1.4-1.4*ease(t/D*1.2),.0,5.2),fz=1.35,alc=4.,fo=1.35,col=(1.,.74,.48),ap=.4,crudo=False)
    im=im*(1-.45*S(.0,.6,t)*np.exp(-(((hX/W-.5)/.23)**2+((hY/1080-.5)/.20)**2)**2).repeat(4,0).repeat(4,1)[...,None])
    return rotulo(im,str(n),.5,.49,300,S(.1,.5,t),esp=10)
@plano('M11d')
def _(t,D):
    a=tw('M11d','Pero el libro'); b=tw('M11d','Y ella'); k1=S(a,a+1.2,t); k2=S(a+1.3,a+2.6,t); H=[dict(f=Y(33),p=(-.62,0,2.),h=1.65,r=(0,.2,-.02),b=.55+.55*k1,pinta=enciende(33,34,k1,(40,170,40),(.30,.64,.28,.66))),dict(f=Y(142),p=(.62,0,2.),h=1.65,r=(0,-.2,.02),b=.55+.55*k2,pinta=enciende(142,56,k2,(40,90,255),(.22,.78,.08,.80)))]
    H+=[dict(f=MI(n),p=(x,y,z),h=1.3,r=(.1*math.sin(i),.3*math.sin(i*2.),.1*math.sin(i*3)),b=.7) for i,(n,x,y,z) in enumerate(((76,-2.,.4,3.6),(146,2.,-.3,3.6),(30,-1.4,-1.1,4.3),(150,1.5,1.1,4.4)))]
    return vuelo(t,H,(-.45*(1-k2)+.45*k2-.4*S(b,D,t),-.03,-.20+.2*t/D),(-.4*(1-k2)+.4*k2-.35*S(b,D,t),0,2.),(-.4+.8*k2,-.4,.6),1.45,fo=1.5,alc=2.)
MAN={'1':(1.,.62,.28),'2':(.36,.60,1.),'3':(.50,1.,.48),'4':(1.,.30,.24),'5':(.86,.45,1.)}
@plano('M11e')
def _(t,D):
    a=tw('M11e','Acertó'); b=tw('M11e','Cada una'); c=tw('M11e','Y ninguna'); L=[m for m in M2 if m[3]][:189+0]; r=np.random.default_rng(3); o=np.argsort(r.permutation(len(L))); H=[]
    for j,m in enumerate(L):
        e=S(a-.6+1.6*o[j]/len(L),a-.2+1.6*o[j]/len(L),t); q=int(m[3]); v=1.; w=b+(q-1)*(c-b)/5.2; f=1+.9*S(w,w+.25,t)*(1-S(w+.5,w+1.1,t)); g=1-.93*S(c+.25+.42*(q-1),c+.7+.42*(q-1),t); H.append((m[1],(.40+.75*e)*f*g,tuple(1+(x-1)*.85*e for x in MAN[m[3]])))
    u=ease(t/D); return muro(t,H,(0,0,2.2),(-1.3+2.0*S(0,D,t),.1-.15*t/D,1.4-1.7*S(a-1.,b+1.5,t)),(-1.6+1.8*S(0,b+1.,t),0,5.2),fz=1.5,alc=4.,fo=1.35,col=(1.,.80,.60),ap=.4)
@functools.lru_cache(1)
def _fin(): # el signo que cierra el renglón, localizado a mano en la foto del folio 111r
    Q=[(0,410,100),(0,498,150),(0,522,370),(0,518,490),(0,526,590),(0,474,630),(0,524,775),(0,526,895),(1,1084,187),(1,1134,365),(2,1772,138),(2,1772,365)]; o=[]
    for p,x,y in Q: X=.70+(x-620.7*p)/.95/2178; Y_=(1089*p+y/.95)/2178; o.append((X-.050,Y_-.012,X+.004,Y_+.011))
    return o
@plano('M11f')
def _(t,D):
    a=tw('M11f','Siete'); b=tw('M11f','Como si el libro'); F_=_fin(); T=[1.6+.42*i for i in range(len(F_))]; f=[S(z,z+.3,t) for z in T]
    return pagina('194',t,D,[(0,.72,.10,.50,-.50,.20,.03),(a/D,.84,.28,.42,-.42,.04,.01),(b/D,.90,.46,.44,-.46,-.10,0),(1,.96,.50,.60,-.52,-.30,-.03)],[(0,.74,.10,.22),(a/D,.84,.26,.20),(1,.95,.48,.24)],1.2,tinte=lambda o:[(sum(cj(o,c)*z for c,z in zip(F_,f)),RO)],som=lambda o:focos(o,[(c[2]-.02,(c[1]+c[3])/2,.075,z) for c,z in zip(F_,f)],.72*S(1.2,2.2,t)),ap=.8)
PRI=[(66,(.120,.110,.227,.143)),(64,(.133,.120,.205,.153)),(30,(.135,.158,.250,.201))]
@plano('M11g')
def _(t,D):
    a=tw('M11g','la primera'); b=tw('M11g','Nunca más'); c=tw('M11g','Puede ser un'); d=tw('M11g','O puede ser su'); r=np.random.default_rng(4); L=[k for k in K if k[2]=='H'][:126]; z=[k[5] for k in L]; o=np.argsort(r.permutation(len(L)))
    def A(t):
        H=[(k[1],.45+(1.1 if u else -.25)*S(.8+1.0*o[j]/126,1.2+1.0*o[j]/126,t),(1.,.62,.45) if u else (1,1,1)) for j,(k,u) in enumerate(zip(L,z))]; return muro(t,H,(0,0,2.2),(-.8+.9*t/a,.05,.2+1.1*S(0,a+.6,t)),(-.8+.9*t/a,0,5.2),cols=21,fz=1.6,alc=4.,fo=1.35,ap=.4)
    def pri(n,b_,t0,t1,s): x,y=(b_[0]+b_[2])/2,(b_[1]+b_[3])/2; return lambda t:pagina(Y(n),t-t0,t1-t0,[(0,x+.12,y+.10,.52,-.46,.12*s,.02),(1,x+.02,y+.01,.24,-.32,-.05*s,0)],[(0,x+.05,y+.02,.20),(1,x,y,.12)],1.15,tinte=lambda o:[(cj(o,b_)*S(.35,.8,t-t0),RO)],som=lambda o:focos(o,[(x,y,.10,1.)],.78*S(.3,1.,t-t0)),ap=.7,s=n)
    m=(c-a)/2; return cortes(t,[(0,A),(a,pri(*PRI[0],a,a+m+.3,1)),(a+m,pri(*PRI[1],a+m,c+.3,-1)),(c,pri(*PRI[2],c,D+.4,1))],.55)
@functools.lru_cache(1)
def _sigue(): # renglones nuevos, montados con trazos del propio libro
    f=TX+'sigue_i.png'
    if not os.path.exists(f):
        G=signos_(); r=np.random.default_rng(12); m=np.zeros((1300,2000),f32); y=60
        for l in range(9):
            x=60+r.integers(0,14)
            while x<1800:
                g=G[r.integers(len(G))]
                if g.shape[1]<34 or g.shape[1]>240: continue
                g=cv2.resize(g,None,fx=1.25,fy=1.25); h,w=g.shape
                if x+w>1930: break
                Y0=int(y+100-h+r.integers(-3,4)); m[Y0:Y0+h,x:x+w]=np.maximum(m[Y0:Y0+h,x:x+w],g[:m.shape[0]-Y0]); x+=w+22+r.integers(0,16)
            y+=126
        cv2.imwrite(f+'.t.png',(m*255).astype(np.uint8)); os.replace(f+'.t.png',f)
    return f
@plano('M11h')
def _(t,D):
    _sigue(); a=tw('M11h','Y siguió'); k=(t-a+.2)/ (D-a)*7.2
    def cp(o): X=(o.x-.10)/.80; Y_=(o.y-.36)/.80; i=lee('sigue_i.png',X,Y_).astype(f32)/255; l=np.floor((Y_*2000-60)/126); q=np.clip(((k-l)-X*.95)*22,0,1); fr=np.clip(1-((k-l)-X*.95)*1.6,0,1); return [(i*q*.93,NEG),(i*q*fr*.9,(.80,.05,.02))]
    return pagina(Y(205),t,D,[(0,.50,.22,.74,-.44,.14,.02),(a/D,.42,.44,.66,-.50,-.10,.02),(1,.52,.62,.86,-.42,.08,-.01)],[(0,.48,.20,.24,.9),(a/D,.36,.42,.22,1.),(1,.54,.60,.28,1.)],1.05,capas=cp,ap=.8)
@plano('M11i')
def _(t,D):
    a=tw('M11i','Se equivocó'); R_=[(i,(.13+.02*(i%2),R194[4+i]-.013,.92,R194[4+i]+.012)) for i in range(18)]; fa=[i%3==1 for i in range(18)]; er=[i for i in range(18) if i%3==2]
    n=min(17.9,(t-.6)/(a-.4)*18); 
    def ti(o): return [(sum(cj(o,b)*S(i-.6,i+.6,n)*(1-S(a-.1,a+.5,t)*(1 if i not in er else 0)) for i,b in R_ if fa[i] or (i in er)) if True else 0,(.86,.06,.02))]
    def so(o): u=R194[4]+(R194[21]-R194[4])*np.clip(n/17.,0,1); return .62*(1-np.exp(-((o.y-u)/.045)**2))*S(.2,.8,t)*(1-S(a-.4,a+.3,t))+.62*S(a-.1,a+.5,t)*(1-np.clip(sum(cj(o,b,.010) for i,b in R_ if i in er),0,1))
    return pagina('193' if False else '194',t,D,[(0,.50,.26,.86,-.48,-.14,.02),(1,.52,.36,.92,-.36,.12,-.01)],[(0,.46,.25,.32),(1,.54,.36,.34)],1.15,tinte=ti,som=so,ap=.7)
def marca(o,B_,f): return [(sum(cj(o,b)*z for b,z in zip(B_,f)),RO)]
@plano('M11j')
def _(t,D):
    a=tw('M11j','De cuatro'); b=tw('M11j','solo hay una.') if 'solo hay una.' in TL['M11j']['txt'] else D*.7; u=ease((t-a+.2)/(b-a+.6)); H=[]; r=np.random.default_rng(9)
    for i,m in enumerate(M2[::2][:96]): an=r.uniform(-1.25,1.25); H.append(dict(f=MI(m[1]),p=(4.4*math.sin(an)*r.uniform(.6,1.2),r.uniform(-1.8,1.8),1.+r.uniform(0,3.7)),h=.9,r=(r.uniform(-.4,.4),an*.6+r.uniform(-.4,.4),r.uniform(-.3,.3)),b=1.1*(1-.96*S(b-1.2,b,t))))
    H+=[dict(f=Y(135),p=(-.72,.0,6.6),h=1.7,r=(0,.12,0),b=.25+1.1*S(b-1.,b+.3,t)),dict(f=Y(152),p=(.72,.0,6.6),h=1.7,r=(0,-.12,0),b=.25+1.1*S(b-1.,b+.3,t))]
    z=-1.2+5.7*S(0,1,u*.0+S(.2,b+1.,t)); return vuelo(t,H,(.5*math.sin(t*.3),.05,z),(0,0,6.6),(0,-.4,z+1.6),1.7,fo=1.4,alc=2.4,niebla=.16,foc=2.4)
@plano('M11k')
def _(t,D):
    a=tw('M11k','Y me acordé'); b=tw('M11k','Desea'); c=tw('M11k','Espera')
    f=[S(.8+.2*i,1.1+.2*i,t) for i in range(4)]; g=[S(2.1+.2*i,2.4+.2*i,t) for i in range(4)]; m=min(a*.52,2.3)
    A=lambda t:pagina(Y(135),t,m+.4,[(0,.52,.80,.62,-.46,-.16,.03),(1,.56,.875,.40,-.34,.05,0)],[(0,.50,.80,.22),(1,.56,.88,.17)],1.15,tinte=lambda o:marca(o,F75,f),som=lambda o:focos(o,[(.56,.885,.17,1.)],.75*S(.5,1.2,t)),ap=.7)
    B_=lambda t:pagina(Y(152),t-m,a-m+.4,[(0,.38,.56,.60,-.46,.16,-.02),(1,.415,.495,.36,-.34,-.05,0)],[(0,.40,.55,.22),(1,.415,.50,.16)],1.15,tinte=lambda o:marca(o,F84,[S(.5+.15*i,.8+.15*i,t-m) for i in range(4)]),som=lambda o:focos(o,[(.415,.50,.15,1.)],.75*S(.3,1.,t-m)),ap=.7,s=3)
    r=np.random.default_rng(5); q=[(('desea','espera')[i%2],r.uniform(.12,.80),.14+.045*i,a+.5+.24*i) for i in range(24)]
    def cp(o): return [(frase(o,w,x,y,.040,HA)*(S(z,z+.3,t)*(1-.55*S(z+1.,z+2.,t))),(.62,.04,.015)) for w,x,y,z in q if t>z]+[(frase(o,'desea',.24,.36,.15,HA)*S(b-.1,b+.3,t),(.62,.03,.01)),(frase(o,'espera',.36,.60,.15,HA)*S(c-.1,c+.3,t),(.62,.03,.01))]
    C=lambda t:pagina('193',t-a,D-a,[(0,.50,.40,.90,-.46,.14,.02),(1,.52,.66,1.02,-.32,-.08,-.01)],[(0,.48,.38,.28),(1,.54,.66,.34)],1.1,queda=lambda o:np.full((H,W),1-.86*S(.1,1.2,t-a),f32),capas=cp,ap=.7,s=5)
    return cortes(t,[(0,A),(m,B_),(a,C)],.6)
def hh_(w,b): return min(.026,(b[2]-b[0]+.008)/ancho(w,1.))
@plano('M11l')
def _(t,D):
    T=[tw('M11l','Es.'),tw('M11l','Pera')]; V=[S(z-.1,z+.35,t) for z in T]; W_=[('es',F75[0]),('pera',F75[1])]
    def cp(o): return [(frase(o,w,b_[0]-.002,b_[1]+.0205-1.65*hh_(w,b_),hh_(w,b_),HA)*v,(.70,.03,.01)) for (w,b_),v in zip(W_,V)]
    return pagina(Y(135),t,D,[(0,.53,.882,.30,-.38,-.10,.02),(1,.488,.882,.150,-.26,.04,-.01)],[(0,.52,.88,.14),(1,.485,.88,.085,.9)],1.1,queda=lambda o:1-sum(cj(o,(b_[0]-.004,b_[1]-.004,b_[2]+.004,b_[3]+.004))*v for (_,b_),v in zip(W_,V)),capas=cp,tinte=lambda o:marca(o,F75,[1-V[0],1-V[1],.55,.55]),som=lambda o:focos(o,[(.487,.885,.085,1.)],.70*S(.2,1.2,t)),ap=.5)
@plano('M11m')
def _(t,D):
    a=tw('M11m','la misma palabra'); b=tw('M11m','Cuatro.'); c=tw('M11m','Con esa misma'); e=tw('M11m','Espera'); T=[a+.35*i for i in range(4)]; f=[S(z,z+.25,t)*(1-.75*S(c,e,t)) for z in T]; k=S(e-.15,e+.35,t); x0,y0,x1,y1=ESP[0]; h=(x1-x0)/ancho('espera',1.)
    return pagina('134',t,D,[(0,.42,.44,.66,-.46,-.20,.03),(b/D,.55,.395,.46,-.38,.02,0),(min(.95,(e-.1)/D),.90,.397,.22,-.30,-.06,-.01),(1,.905,.396,.20,-.28,-.06,-.02)],[(0,.40,.42,.26),(b/D,.54,.39,.22),(1,.92,.40,.14)],1.15,tinte=lambda o:[(cj(o,q)*z,RO) for q,z in zip(CUA,f)]+[(cj(o,ESP[0])*S(c+.6,c+1.3,t)*(1-k),RO)],queda=lambda o:1-k*cj(o,ESP[0]),capas=lambda o:[(frase(o,'espera',x0-.002,y0+.0142-1.72*h,h*1.04,fr=np.clip((t-e+.15)/.7,0,1)),(.72,.03,.01))],som=lambda o:focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.07,z) for q,z in zip(CUA,f)]+[((x0+x1)/2,(y0+y1)/2,.085,S(c+.4,c+1.4,t))],.80*S(a-.4,a+.4,t)),ap=.6)
@plano('M11n')
def _(t,D):
    a=tw('M11n','Esa clave'); b=tw('M11n','De cada cuatro'); c=tw('M11n','Y una frase'); WW=['espera','deselo','pesare','lapeda','desea','selopa','perade','olsade','pera','dalepo','edesar','pasedo']; ok=(0,4,8)
    def cp(o):
        L=[]
        for i,w in enumerate(WW):
            x=.12+.285*(i%3)+.02*(i//3%2); y=.22+.135*(i//3); z=.5+.13*i; q=S(z,z+.4,t); u=np.clip((t-b-.12*((i*5)%12))/1.2,0,1) if i not in ok else 0
            if q>0 and u<1: L.append((frase(o,w,x+.03*u*(-1)**i,y+.55*u*u,.060,HA)*q*(1-u**2),(.66,.04,.015) if i in ok else NEG))
        return L
    return pagina(TX+'carta1665_l.png',t,D,[(0,.48,.36,.94,-.44,-.16,.03),(b/D,.50,.48,1.06,-.36,.04,0),(1,.46,.44,.92,-.30,.10,-.01)],[(0,.40,.36,.26,1.),(b/D,.50,.50,.34,1.),(1,.42,.44,.24,.85)],1.05,capas=cp,ap=.7)
@plano('M11o')
def _(t,D):
    a=tw('M11o','Miré tanto'); return escena('lupa',t,D,[(0,.46,.46,1.10,-.02,0,0,-.004),(1,.52,.50,3.0,.02,.006,0,.012)],dict(vela=1.-.35*S(a+1.,D,t),frio=.8),1.45)
@plano('M11p')
def _(t,D):
    a=tw('M11p','Y el libro mezclado'); C=json.load(open(TX+'pal_194.json')); r=np.random.default_rng(8); X=[C[i] for i in r.permutation(len(C)) if .16<C[i][0]<.86 and .22<C[i][1]<.98][:44]; k=S(.4,2.6,t); z=S(3.,3.6,t)
    def mu(o): n=ruido(1024,6,4); q=k*(1-S(2.6,3.6,t))+.0; u=np.floor(o.x*520+t*22).astype(int)&1023; v=np.floor(o.y*520-t*17).astype(int)&1023; p=S(.4,3.2,t)*.045; n2=ruido(1024,9,21); u2=np.floor(o.x*700).astype(int)&1023; v2=np.floor(o.y*700).astype(int)&1023; return (n[v,u]-.5)*.09*q+(n2[v2,u2]-.5)*p*0,(n[u,v]-.5)*.06*q
    f=[(S(3.4+.03*i,3.7+.03*i,t) if t<a+.2 or i%9<4 else 1)*(1 if i%9<4 else 1-S(a+.2+.05*(i%11),a+.7+.05*(i%11),t)) for i in range(len(X))]
    return pagina('194',t,D,[(0,.50,.52,.92,-.44,-.14,.02),(1,.52,.62,1.02,-.32,.10,-.01)],[(0,.46,.50,.34),(1,.54,.62,.38)],1.15,mueve=mu,tinte=lambda o:[(sum(cj(o,b)*q for b,q in zip(X,f)),RO)],som=lambda o:focos(o,[((b[0]+b[2])/2,(b[1]+b[3])/2,.075,q) for b,q in zip(X,f)],.78*S(2.8,3.6,t)),ap=.7)
@plano('M11q')
def _(t,D):
    a=tw('M11q','La máquina'); b=tw('M11q','Sabe imitar'); c=tw('M11q','Lo único'); k=S(c,D-.2,t); H=[]
    for j,m in enumerate([m for m in M2 if m[3]][:189]): e=S(a,a+.8,t)*(1-S(b-.3,b+.3,t)); g=S(b,b+.8,t)*(1-S(c-.3,c+.3,t)); C1=VE if m[2]=='H' else AZ if m[2]=='B' else (1.,.6,.3); C2=MAN[m[3]]; H.append((m[1],(.9+.35*(e+g))*(1-.97*S(c+.3+1.6*((j*37)%189)/189,c+1.2+1.6*((j*37)%189)/189,t)),tuple(1+(C1[i]-1)*.8*e+(C2[i]-1)*.85*g for i in range(3))))
    return muro(t,H,(0,0,2.2),(1.1-1.5*S(0,D,t),-.1+.15*t/D,.9-1.3*S(0,c,t)+.9*k),(1.3-1.5*S(0,c+1.,t),0,5.2),fz=1.5,alc=4.,fo=1.35,col=(1.,.80,.60),ap=.4)
