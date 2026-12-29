from esp import *; from parte_03 import HA,NEG
@functools.lru_cache(1)
def nieve(): # textura de nieve con un rastro de pisadas que se aleja
    f='/tmp/voy/tx/nieve.png'
    if not os.path.exists(f):
        w,h=1600,4200; y,x=np.mgrid[0:h,0:w].astype(f32); g=np.zeros((h,w),f32)
        for e,a in ((420,.55),(150,.28),(52,.12),(14,.05)): r=np.random.default_rng(int(e)).normal(0,1,(h//8,w//8)).astype(f32); r=cv2.resize(B(r,e/8),(w,h)); g+=r/r.std()*a*.4
        n=np.random.default_rng(1).normal(0,1,(h,w)).astype(f32); z=g; k=0; Y0=h-160
        while Y0>30:
            cx=800+230*math.sin(Y0/900.)+(38 if k%2 else -38); an=.25*math.cos(Y0/900.); X=(x-cx)*math.cos(an)+(y-Y0)*math.sin(an); Z=(y-Y0)*math.cos(an)-(x-cx)*math.sin(an); d=np.minimum(np.hypot(X/24,(Z+18)/40),np.hypot(X/19,(Z-30)/27)); z=z-2.0*(1-sm(.35,1.35,d)); Y0-=128; k+=1
        gx=cv2.Sobel(z,5,1,0,ksize=3); gy=cv2.Sobel(z,5,0,1,ksize=3); l=np.clip(.62+gx*1.0+gy*1.3+n*.018,0.03,1.15); cv2.imwrite(f,(np.clip(l[...,None]*np.array((205,190,176)),0,255)).astype(np.uint8))
    return f
def nevada(im,t,f=1.):
    r=np.random.default_rng(3)
    for c,(n,s,v) in enumerate(((420,1.2,60),(170,2.4,120),(46,6.5,230))):
        a=np.zeros((H//2,W//2),f32); X=r.uniform(0,1,(n,3)); 
        for x,y,p in X: cv2.circle(a,(int(((x*W+90*math.sin(t*.7+p*9)-t*v*.7)%W)*8),int(((y*H+t*v*(.8+.4*p))%H)*8)),int(s*4*(.6+p)),float(.35+.6*p),-1,cv2.LINE_AA,4)
        im=1-(1-im)*(1-up_h(B(a,.4+s*.28))[...,None]*np.array((.62,.74,.95),f32)*f*(.55 if c<2 else .30))
    return im
def up_h(a): return cv2.resize(a,(W,H),interpolation=1)
@plano('M07a')
def _(t,D):
    a=tw('M07a','La policía'); b=tw('M07a','En 1890'); nieve()
    def som(o): return np.clip(sm(.5,2.4,o.t/ max(o.t.min(),1e-3)*.42),0,1)*.86
    im=cortes(t,[(0,lambda t:escena('abierto',t,a+.3,[(0,.50,.56,1.35,.02,0,0,0),(1,.50,.50,1.08,0,0,0,0)],dict(vela=.9,frio=.8),1.45)),
     (a-.2,lambda t:nevada(pagina(nieve(),t-a+.2,D-a+.2,[(0,.50,2.05,.80,-1.20,-.05,.02),(1,.52,1.35,.62,-1.25,.10,-.02)],[(0,.75,1.7,.70,.75),(1,.75,.9,.70,.75)],1.05,col=(.40,.56,.92),amb=(.012,.020,.040),som=som,ap=.5,rel=.0,pol=0),t,1.5))],1.)
    return rotulo(im,'1890',.5,.22,150,S(b,b+.8,t)*(1-S(D-.7,D-.1,t)),esp=22)
@plano('V06a')
def _(t,D):
    a=tw('V06a','Promete'); 
    im=cortes(t,[(0,lambda t:escena('estante',t,a+.4,[(0,.36,.50,1.30,-.03,0,0,0),(1,.52,.50,1.02,.02,0,0,0)],dict(vela=1.,frio=.7),1.5)),(a,lambda t:escena('entreabre',t-a,D-a,[(0,.50,.50,1.30,0,0,0,0),(1,.52,.52,1.08,0,0,0,0)],dict(vela=1.-.6*S(.6,D-a,t-a),frio=.9,dentro=.9*(1-S(.8,D-a-.3,t-a))),1.7))],.8)
    return rotulo(im,'1912',.5,.22,150,S(.2,.9,t)*(1-S(2.6,3.3,t)),esp=22)
@plano('V06b')
def _(t,D):
    a=tw('V06b','Solo le falta')
    return pagina(Y(120),t,D,[(0,.36,.62,.62,-.56,-.25,.05),(a/D,.27,.39,.36,-.36,.05,.10),(1,.27,.375,.28,-.28,.05,.22)],[(0,.36,.50,.26),(1,.27,.37,.15)],1.2,som=lambda o:cabeza(o,.60-.15*S(a-.6,D,t),.44,.24,-.4,.13,.9*S(a-.8,a+.6,t)),ap=.9)
@plano('V06c')
def _(t,D):
    a=tw('V06c','En 1921'); k=ease((t-a+.9)/2.2)
    im=vuelo(t,[dict(f='tit0.png',p=(.25*(1-k),.02+.5*(1-k),1.55+3.2*(1-k)),h=1.15,r=(-.5*(1-k)+.05,.5*(1-k)-.12+.05*t/D,.6*(1-k)-.03),b=S(a-1.,a,t)*.95)]+[dict(f=Y(n),p=(x,y+.05*math.sin(t*.6+i),z),h=1.3,r=(.2*math.sin(i*2),.4*math.sin(i*3+t*.05),.3*math.sin(i*5)),b=1.15) for i,(n,x,y,z) in enumerate(((121,-1.9,-.3,3.4),(141,1.8,.3,3.7),(76,-.6,.9,4.3),(133,.9,-.9,4.6),(194,-2.6,1.,5.2),(64,2.7,-.8,5.4)))],(.5-.5*t/D,.10-.12*t/D,-.75+.75*t/D),(.0,.0,2.),(-.35,-.45,.9),1.6,alc=2.4,fo=1.55,niebla=.10)
    return im
@plano('V06d')
def _(t,D):
    a=tw('V06d','en signos'); return escena('lupa',t,D,[(0,.44,.44,1.05,-.02,0,0,-.004),(a/D,.50,.50,1.45,0,.004,0,0),(1,.535,.52,2.5,.02,.006,0,.006)],dict(vela=1.,frio=.8),1.45)
def micro(o,k,cx=.3025,cy=.508): # taquigrafía diminuta dentro del trazo: la que él creía ver
    T=tex('signos_mosaico.png')[...,0].astype(f32)/255; a=cv2.remap(T,np.mod((o.x-cx)*5200,T.shape[1]).astype(f32),np.mod((o.y-cy)*5200,T.shape[0]).astype(f32),1,borderMode=cv2.BORDER_WRAP); return a*np.clip(o.ink*2.4,0,1)*k
def mosaico():
    f=TX+'signos_mosaico.png'
    if os.path.exists(f): return
    r=np.random.default_rng(4); m=np.zeros((420,420),np.uint8)
    for i in range(150):
        x,y=r.integers(8,410,2); q=r.integers(0,5); s=int(r.integers(4,9))
        if q==0: cv2.ellipse(m,(int(x),int(y)),(s,s//2+1),int(r.integers(0,180)),0,int(r.integers(150,360)),255,2,cv2.LINE_AA)
        elif q==1: cv2.line(m,(int(x),int(y)),(int(x+s*1.6),int(y-s)),255,2,cv2.LINE_AA)
        elif q==2: cv2.polylines(m,[np.array([(x,y),(x+s,y-s),(x+2*s,y),(x+2*s,y+s)],np.int32)],False,255,2,cv2.LINE_AA)
        elif q==3: cv2.circle(m,(int(x),int(y)),s//2,255,2,cv2.LINE_AA)
        else: cv2.line(m,(int(x),int(y-s)),(int(x),int(y+s)),255,2,cv2.LINE_AA); cv2.line(m,(int(x),int(y)),(int(x+s),int(y-s//2)),255,2,cv2.LINE_AA)
    cv2.imwrite(f,m)
mosaico()
@plano('V06e')
def _(t,D):
    a=tw('V06e','Cree que'); b=tw('V06e','En uno'); c=tw('V06e','Aunque')
    A=lambda t:pagina('194',t,b+.3,[(0,.330,.505,.26,-.46,.16,.03),(1,.3035,.508,.060,-.24,-.04,0)],[(0,.29,.48,.14),(1,.29,.495,.07,.55)],1.1,capas=lambda o:[(micro(o,S(1.2,3.,t)),(1.,.62,.22))],ap=.5)
    C=lambda t:pagina(Y(123),t-b,c-b+.4,[(0,.165,.23,.36,-.42,.16,.02),(1,.150,.215,.20,-.26,-.02,-.30)],[(0,.14,.20,.16,.9),(1,.15,.21,.10,.8)],1.1,col=(.62,.62,.95),amb=(.010,.018,.040),ap=.7)
    E=lambda t:pagina('194',t-c,D-c,[(0,.3035,.508,.060,-.24,.05,0),(1,.300,.508,.075,-.26,-.08,.04)],[(0,.29,.495,.07,.55),(1,.31,.49,.07,.55)],1.1,capas=lambda o:[(micro(o,1-S(.3,1.5,t-c)),(1.,.62,.22)),(micro(o,S(1.4,2.6,t-c),.3417,.531),(1.,.30,.10))],ap=.5)
    return cortes(t,[(0,A),(b,C),(c,E)],.7)
@plano('V06f')
def _(t,D):
    a=tw('V06f','Dos años'); k=S(1.0,2.2,t)*(1-S(a,a+1.2,t))
    im=escena('lupa',t,D,[(0,.535,.52,1.9,.02,.006,0,.006),(1,.47,.48,1.05,-.02,0,0,0)],dict(vela=1-.86*k,frio=.8+.5*k),1.45,vida=max(1-k,.35)); return rotulo(im,'1926',.5,.20,150,S(.3,1.,t)*(1-S(a-1.,a-.3,t)),esp=22)
@plano('V06g')
def _(t,D): return pagina('194',t,D,[(0,.40,.55,.42,-.50,-.18,.03),(1,.3035,.508,.075,-.26,.04,0)],[(0,.55,.52,.24,.5),(.4,.36,.50,.20,1.),(1,.29,.495,.075,.6)],1.1,som=lambda o:cabeza(o,.86-.05*t/D,.60,.30,-.3,.13,.9*(1-S(D*.55,D,t))),ap=.6)
@plano('V06h')
def _(t,D):
    a=tw('V06h','Eran grietas'); k=S(a-.15,a+.9,t)
    def qu(o): g=grietas(o.x,o.y,150.,3); g2=grietas(o.x+.37,o.y,420.,5); w=.030+.17*k; return 1-k*np.clip(np.maximum(1-sm(w*.5,w,g),.75*(1-sm(w*.4,w*.9,g2))),0,1)
    return pagina('194',t,D,[(0,.3035,.508,.062,-.24,.04,0),(a/D,.303,.508,.048,-.22,0,0),(1,.312,.512,.115,-.34,-.10,-.02)],[(0,.29,.495,.065,.6),(a/D,.292,.497,.055,.55),(1,.30,.49,.10,.75)],1.1,queda=qu,capas=lambda o:[(micro(o,1-S(a-.5,a,t)),(1.,.62,.22))],ap=.4)
ROM=['AMOR','ROMA','RAMO','MORA','ARMO']
@plano('V06i')
def _(t,D):
    a=tw('V06i','Había que'); b=tw('V06i','Y con tantas'); T=[a-.4,a+.9,b-.1,b+1.4]; j=sum(t>z for z in T); X0=.18; an_=.155
    def idx(w): return {c:i for i,c in enumerate(w)}
    def cp(o):
        L=[]
        for c in 'AMOR':
            x=idx(ROM[0])[c]*1.; y=0.
            for i,z in enumerate(T): k=ease((t-z)/.9); x=mz(x,idx(ROM[i+1])[c],k); y+=(-1)**('AMOR'.index(c)+i)*.075*math.sin(math.pi*k)
            L.append((frase(o,c,X0+x*an_,.235+y,.17,'im-fell-english'),(.62,.04,.015) if j%2 else NEG))
        return L
    return pagina(TX+'puerta_l.png',t,D,[(0,.50,.36,.95,-.46,-.14,.03),(1,.50,.34,.84,-.34,.10,-.01)],[(0,.36,.30,.26,1.),(1,.56,.34,.26,1.)],1.05,capas=cp,ap=.7)
@plano('V06j')
def _(t,D):
    k=S(D*.35,D-.2,t)
    def qu(o): g=grietas(o.x,o.y,150.,3); g2=grietas(o.x+.37,o.y,420.,5); w=.20; return 1-np.clip(np.maximum(1-sm(w*.5,w,g),.75*(1-sm(w*.4,w*.9,g2))),0,1)*(1-.0*k)
    return pagina('194',t,D,[(0,.312,.512,.115,-.34,-.10,-.02),(1,.36,.54,.40,-.50,.12,.03)],[(0,.30,.49,.10,.75),(1,.38,.50,.18,.35)],1.1,queda=qu,som=lambda o:np.full((H,W),.62*k,f32),ap=.6)
