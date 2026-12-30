from esp import *; from esp import _pir; from parte_03 import HA,NEG,letras; from parte_06 import RJ
TI=[(1,-.55,-.20,2.1,.10),(2,.60,.16,2.6,-.13),(3,-.30,.30,3.2,.20),(4,.25,-.42,3.7,-.08),(0,-.9,.45,4.3,.15)]
@plano('V08a')
def _(t,D):
    a=tw('V08a','Y todas'); H=[]
    for i,(n,x,y,z,g) in enumerate(TI[::-1]): k=ease((t-i*.62+.9)/1.3); H.append(dict(f='tit%d.png'%n,p=(x,y-2.2*(1-k)+.02*math.sin(t+i),z-.55*(1-k)),h=.98,r=(-.6*(1-k),.12*math.sin(i*2),g+1.1*(1-k)*(-1)**i),b=1.))
    for i,(n,x,y,z) in enumerate(((194,-1.9,-.4,4.8),(141,1.9,.4,5.0),(121,.8,1.3,5.4),(64,-1.2,-1.3,5.6))): H.append(dict(f=Y(n),p=(x,y,z),h=1.5,r=(.2*math.sin(i),.3*math.sin(i*3+t*.05),.3*math.sin(i*5)),b=.8))
    return vuelo(t,H,(.35-.7*t/D,-.05,-.55+.45*t/D),(.0,.0,2.4),(-.3,-.6,.5),1.6,fo=1.5,alc=2.2)
@plano('V08b')
def _(t,D):
    a=tw('V08b','Vendía'); b=tw('V08b','¿Y si lo'); n=7+max(t-b+.5,0)*1.5
    return cortes(t,[(0,lambda t:escena('entreabre',t,a+.4,[(0,.52,.52,1.25,0,0,0,0),(1,.50,.50,1.05,0,0,0,0)],dict(vela=1.3,frio=1.4,dentro=2.2*S(.2,1.2,t)),2.2)),(a,lambda t:escena('estante',t-a,b-a+.4,[(0,.62,.50,1.30,.02,0,0,0),(1,.50,.50,1.05,-.02,0,0,0)],dict(vela=1-.5*S(1.5,b-a,t-a),frio=.8),1.5)),
     (b-.2,lambda t:pagina('194',t-b+.2,D-b+.2,[(0,.40,.26,.52,-.50,-.12,.02),(1,.55,.30,.60,-.42,.06,0)],[(0,.36,.24,.17,1.),(1,.55,.30,.20,1.)],1.1,queda=letras('194',n),som=lambda o:np.maximum(pluma_s(o,.085+.845*(n%1),R194[min(int(n),40)]+.01,-.95,.45,.85),cabeza(o,.98,.46,.34,-.35,.13,.75)),ap=.7))],.7)
@plano('V08c')
def _(t,D):
    a=tw('V08c','Y Baresch'); 
    return vuelo(t,[dict(f=Y(193),p=(-.55-.3*S(a-.3,a+1.,t),.0,2.2),h=1.7,r=(0,.2,-.03),b=1.1-.65*S(a-.2,a+.9,t)),dict(f='carta1639.png',p=(.62-.12*S(a-.4,a+1.,t),.06,2.9-1.*S(a-.5,a+1.,t)),h=1.7,r=(0,-.28+.14*S(a,D,t),.05),b=.3+.85*S(a-.4,a+.7,t)),dict(f=Y(64),p=(-1.6,.2,3.6),h=1.6,r=(.1,.4,.2),b=.6),dict(f=Y(133),p=(1.7,-.3,3.8),h=1.6,r=(-.1,-.4,-.15),b=.6)],(-.4+.7*S(0,D,t),-.05,-.25+.25*t/D),(-.35+.6*S(a-.5,a+1.2,t),.03,2.2),(-.1+.3*t/D,-.45,.6),1.55,fo=1.5,alc=1.9)
LT=['aqua','calida','flores','lune','balnea','sanat','matrix','herba','dolor','nocte','unda','capita']
@plano('V08d')
def _(t,D):
    a=tw('V08d','Los especialistas'); b=tw('V08d','No tenía'); r=np.random.default_rng(3); P_=[(.235+.205*(i%3)+.006*r.normal(),.375+.078*(i//3)+.006*r.normal()) for i in range(12)]; V=[S(1.2+.22*i,1.6+.22*i,t)*(1-S(b-.4+.10*((i*7)%12),b+.3+.10*((i*7)%12),t)) for i in range(12)]
    def cp(o): return [(frase(o,LT[i],x-.0,y+.12*(1-S(0,1,1-0))+.05*S(b-.4,D,t)*(i%3),.047,'uncial-antiqua')*V[i]*.95,(.72,.04,.015)) for i,(x,y) in enumerate(P_) if V[i]>.01]
    return pagina('141',t,D,[(0,.48,.95,.78,-.50,-.16,.03),(.45,.52,.52,.72,-.42,.04,0),(1,.52,.50,.84,-.36,.12,-.01)],[(0,.42,.90,.26,1.),(.45,.50,.50,.26,1.),(1,.52,.48,.30,.8)],1.1,capas=cp,som=lambda o:.66*S(.8,1.8,t)*(1-S(b+.6,D,t)*.6)*(1-np.clip(sum(foco_(o,x+.05,y+.03,.075,.8)*v for (x,y),v in zip(P_,V)),0,1)),ap=.7)
@plano('V08e')
def _(t,D):
    a=tw('V08e','con las letras'); b=tw('V08e','En su estudio'); c=tw('V08e','ninguna'); I,_c=None,None
    def A(t): k=ease((t+.4)/2.0); return vuelo(t,[dict(f='tit2.png',p=(.3*(1-k),.02+.3*(1-k),1.75+1.6*(1-k)),h=1.15,r=(-.3*(1-k),.35*(1-k)-.10+.05*t/a,.3*(1-k)+.02),b=1.05),dict(f='tit1.png',p=(-1.3,.3,3.2),h=1.1,r=(0,.3,.2),b=.5),dict(f='tit4.png',p=(1.4,-.3,3.5),h=1.1,r=(0,-.3,-.2),b=.5)],(-.2+.4*t/a,-.02,-.2+.3*t/a),(0,0,2.),(-.4,-.5,.6),1.5,fo=1.55)
    W1=['שמים','אור','בית','לילה','מים','ספר','דבר','אדם']; 
    def B_(t):
        k=S(a-.2,a+1.2,t); q=S(b,c+1.4,t); C=json.load(open(TX+'pal_194.json')); r=np.random.default_rng(6); X=[C[i] for i in r.permutation(len(C)) if .3<C[i][0]<.72 and .34<C[i][1]<.66][:16]
        def mu(o): n=ruido(1024,6,4); u=np.floor(o.x*560+t*14).astype(int)&1023; v=np.floor(o.y*560-t*11).astype(int)&1023; z=k*(1-S(b-.6,b+.8,t)); return (n[v,u]-.5)*.05*z,(n[u,v]-.5)*.03*z
        return pagina('194',t-a,D-a,[(0,.46,.46,.56,-.48,-.16,.03),(1,.52,.52,.80,-.38,.10,-.01)],[(0,.42,.44,.22,1.),(1,.54,.52,.26,.8)],1.1,mueve=mu,tinte=lambda o:[(sum(cj_(o,x)*S(b-1.2+.1*i,b-.8+.1*i,t)*(1-S(c-.4+.09*i,c+.1+.09*i,t)) for i,x in enumerate(X)),(.80,.05,.02))],ap=.8)
    return cortes(t,[(0,A),(a-.2,B_)],.7)
def cj_(o,b,g=.004): return caja(o,b[0]-.002,b[1],b[2]+.002,b[3],g)
@plano('V08f')
def _(t,D):
    a=tw('V08f','La universidad'); k=S(a+.4,D-.2,t)
    def P1(a_): # la noticia se queda en blanco
        h,w=a_.shape[:2]; n=cv2.resize(ruido(1024,18,5),(w,h)); m=np.clip((k*1.35-n*.75-.25*np.linspace(0,1,h)[:,None])*6,0,1)[...,None]; l=a_[...,:3].astype(f32); pa=cv2.resize(_pir('puerta_l.png')[0][...,:3],(w,h),interpolation=cv2.INTER_AREA).astype(f32); return np.dstack([(l*(1-m)+pa*m).astype(np.uint8),a_[...,3]])
    return vuelo(t,[dict(f='tit3.png',p=(0,.02,1.75),h=1.15,r=(-.04,-.10+.16*t/D,-.02),b=1.05-.25*k,pinta=P1),dict(f=Y(133),p=(-1.5,.2,3.4),h=1.6,r=(.1,.4,.1),b=.8),dict(f=Y(148),p=(1.6,-.2,3.6),h=1.6,r=(-.1,-.4,-.1),b=.8)],(.25-.4*t/D,-.04,-.25+.40*t/D),(0,0,2.),(-.35,-.45,.6),1.5,fo=1.55)
@plano('V08g')
def _(t,D):
    a=tw('V08g','En 2003'); b=tw('V08g','con una tabla'); c=tw('V08g','Pero ese truco')
    im=cortes(t,[(0,lambda t:pagina('193',t,a+.4,[(0,.46,.40,.70,-.52,-.18,.03),(1,.55,.60,.86,-.40,.08,0)],[(0,.42,.38,.24),(1,.55,.58,.32)],1.1,queda=lambda o:1-S(1.6,a+.2,t)*sm(.3,.7,lee_ruido(o.x,o.y,340.))*.85,ap=.8)),(a-.1,lambda t:escena('rejilla',t-a+.1,D-a+.1,[(0,.46,.44,1.10,-.03,0,0,-.004),((b-a+.5)/(D-a),.53,.56,1.75,.0,.004,0,0),(1,.50,.50,1.06,.03,0,0,.004)],dict(vela=1-.35*S(c,D,t),frio=.8),1.5))],.8)
    return im
@plano('V08h')
def _(t,D):
    T=[tw('V08h',x) for x in('Un sabio','Un manual','Hebreo','Unas monjas','El mismo')]; N=['BACON','MEDICINA','HEBREO','UNAS MONJAS']; C=[(1.,.62,.31),(.40,.95,.55),(.45,.60,1.),(1.,.40,.32)]; i=max(0,sum(t>=x-.1 for x in T[:4])-1); w=[S(T[j]-.2,T[j]+.25,t)*(1-(S(T[j+1]-.2,T[j+1]+.25,t))) for j in range(4)]; e=S(T[4]-.2,T[4]+.6,t); col=tuple(sum(w[j]*C[j][c] for j in range(4))+e*C[0][c]+max(0,1-sum(w)-e)*C[0][c] for c in range(3)); Wx=[ancho(n,.15,'im-fell-english') for n in N]
    return pagina('194',t,D,[(0,.50,.40,.78,-.44,-.14,.02),(1,.52,.56,.98,-.32,.10,-.01)],[(0,.44,.38,.28),(1,.52,.54,.36)],1.1,col=col,queda=lambda o:1-.78*(1-e)*S(.1,.6,t),capas=lambda o:[(frase(o,N[j],.51-Wx[j]/2,.33+.06*t/D,.15,'im-fell-english')*w[j]*.95,(.55,.03,.012)) for j in range(4) if w[j]>.01],ap=.7)
@plano('V08i')
def _(t,D):
    k=S(.3,2.2,t); b=tw('V08i','lo que llevabas')
    cz=lambda o:busto(o,.52,.47,.30)
    def gl(o): h=np.clip(o.ink*2.6,0,1)*np.clip(cz(o)*1.4-.4,0,1)*S(b-.4,b+1.4,t); return (h*.8+up(B(h[::4,::4],4))*.6)[...,None]*np.array((1.,.30,.08),f32) # dentro de quien mira, las letras arden
    return pagina('194',t,D,[(0,.52,.60,1.0,-.34,.10,.01),(1,.52,.57,.74,-.24,-.04,0)],[(0,.50,.58,.36,1.),(1,.52,.55,.36,.75)],1.1,som=lambda o:cz(o)*.95*k,glow=gl,ap=.6)
