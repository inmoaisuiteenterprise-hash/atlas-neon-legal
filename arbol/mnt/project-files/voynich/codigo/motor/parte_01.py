from pl import *
# folio 75r: dónde está cada palabra (x0,y0,x1,y1 en anchos de hoja)
ESP=[(.8675,.386,.9445,.406),(.818,.363,.897,.383),(.523,.408,.602,.428),(.7255,.197,.822,.217),(.698,.461,.790,.487)] # las que la clave lee «espera»
CUA=[(.250,.372,.335,.395),(.527,.379,.604,.402),(.604,.379,.680,.403),(.689,.381,.765,.405)] # la misma palabra, cuatro veces
def cj(o,b,g=.004): return caja(o,b[0]-.002,b[1],b[2]+.002,b[3],g)
RO=(.80,.05,.02)
@plano('V01a')
def _(t,D):
    a=tw('V01a','No se ha')
    return pagina('194',t,D,[(0,.30,.44,.20,-.62,-.30,.05),(.45,.44,.50,.34,-.52,-.12,.02),(1,.52,.60,.62,-.40,.10,-.02)],[(0,.18,.40,.10),(.5,.40,.44,.20),(1,.40,.50,.30)],1.25,som=lambda o:cabeza(o,1.02-.36*S(a-.8,D+.6,t),.66,.42,-.22,.13,.93*S(a-.9,a+.9,t)),ap=.8)
@plano('M01a')
def _(t,D):
    a=tw('M01a','una palabra'); b=tw('M01a','veintisiete'); e=tw('M01a','Espera'); T=[a,b,b+.45,b+.8,b+1.1]; k=S(a-.4,b+.4,t); c=S(e-.15,e+.35,t)
    def mu(o): # las letras tiemblan mientras la máquina busca; se paran al encontrarla
        q=(1-S(a-.2,b+.4,t))*S(.2,1.4,t); n=ruido(1024,5,4); X=np.floor(o.x*900+t*60).astype(int)&1023; Y_=np.floor(o.y*900-t*45).astype(int)&1023; return (n[Y_,X]-.5)*.030*q,(n[X,Y_]-.5)*.024*q
    f=[S(z,z+.35,t)*(1 if i==0 else 1-.85*S(e-.5,e+.3,t)) for i,z in enumerate(T)]
    x0,y0,x1,y1=ESP[0]; h=(x1-x0)/ancho('espera',1.)
    def gl(o): return sum(brilla(o,cj(o,q)*(1-c if i==0 else 1),ROJO,.30*z) for i,(q,z) in enumerate(zip(ESP,f)))+(lambda A:A[...,None]*np.array(ROJO,f32)*.8+up3(B(cv2.resize(A,(W//4,H//4),interpolation=3),7))[...,None]*np.array(ROJO,f32)*.8)(frase(o,'espera',x0-.002,y0+.0142-1.72*h,h*1.04,fr=np.clip((t-e+.15)/.75,0,1)))
    return pagina('134',t,D,[(0,.60,.62,1.02,-.30,.12),(b/D*.92,.74,.36,.62,-.34,.02),(min(.94,(e+.1)/D),.905,.395,.24,-.30,-.05),(1,.905,.395,.215,-.28,-.06)],[(0,.45,.55,.40),(.5,.72,.36,.32),(1,.93,.40,.17)],1.15,mueve=mu,queda=lambda o:1-c*cj(o,ESP[0]),tinte=lambda o:[(cj(o,q)*z,RO) for q,z in zip(ESP,f)],glow=gl,som=lambda o:focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.075,z*.95) for q,z in zip(ESP,f)],.80*k),ap=.7)
@plano('M01b')
def _(t,D):
    b=tw('M01b','Y por qué'); T=[.6,1.1,1.6,2.1,b+1.4]; f=[1-S(z,z+.7,t) for z in T[::-1]]; k=1-.75*S(0,1.6,t)
    return pagina('134',t,D,[(0,.80,.36,.52,-.30,-.05),(1,.64,.50,.98,-.42,.14)],[(0,.88,.40,.24,1.),(.6,.80,.42,.34,.95),(1,.93,.34,.28,.40)],1.15,glow=lambda o:sum(brilla(o,cj(o,q),ROJO,.30*z) for q,z in zip(ESP,f)),tinte=lambda o:[(cj(o,q)*z,RO) for q,z in zip(ESP,f)],som=lambda o:np.maximum(focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.075,z*.95) for q,z in zip(ESP,f)],.80*k),mano(o,1.32-.52*S(b-.6,D+.4,t),.80-.26*S(b-.6,D+.4,t),-2.75,.36,.55,t,.07,.92*S(b-.8,b+.4,t))),ap=.8)
@plano('V01b')
def _(t,D):
    b=tw('V01b','Y son las')
    return pagina(Y(205),t,D,[(0,.70,.23,.62,-.42,.25,.05),(.45,.44,.165,.42,-.40,.10,.02),(1,.52,.165,.36,-.34,-.08,-.01)],[(0,.86,.24,.10,.9),(.40,.40,.17,.12,.85),(1,.55,.175,.13,.8)],1.05,som=lambda o:cabeza(o,.90-.16*S(b-.4,D,t),.36-.05*S(b-.4,D,t),.17,-.35,.13,.9*S(b-.6,b+.6,t)),ap=.6)
@plano('V01c')
def _(t,D):
    M=[(.62,.13),(.89,.13),(.13,.39),(.36,.38),(.60,.38),(.86,.38),(.14,.63),(.39,.62),(.62,.62),(.87,.62)]; b=tw('V01c','Los dos'); T=[-.2+i*(b-.25)/10 for i in range(10)]
    return pagina(TX+'meses.png',t,D,[(0,.56,.38,1.14,-.26,-.10),(.5,.51,.38,1.08,-.26,.0),(1,.30,.17,.66,-.34,.12)],[(0,.70,.25,.50),(.5,.55,.36,.50),(1,.27,.15,.26)],1.35,som=lambda o:focos(o,[(x,y,.125,S(z,z+.2,t)*(1-.55*S(z+.35,z+1.,t))) for (x,y),z in zip(M,T)]+[(.25,.13,.22,.33*S(b-.1,b+.5,t)*(1-.8*S(b+1.2,D,t)))],.88),ap=.5)
def carta_pinta(nom,T,t,v=.5,rojo=None,fr=0.): # T[i]=segundo en que se borra la palabra i (None: se queda)
    n=len(cajas(nom)); k=np.ones(n+1,f32)
    for i,q in enumerate(T): k[i+1]=1. if q is None else 1-S(q,q+v,t)
    def f(U,V,m):
        a=doc_uv(nom,U,V,lambda d,u,w:np.clip(k[np.clip(d,0,n)]*1.6-.6*lee_ruido(u,w,900.),0,1)*(m>=0)); o=1-a[...,None]*(1-np.array((.10,.055,.035),f32))
        if rojo is not None and fr>0: b=doc_uv(nom,U,V,lambda d,u,w:(d==rojo+1)*(m>=0)); o=o*(1-b[...,None]*fr)+b[...,None]*fr*np.array((2.2,.22,.10),f32)
        return o
    return f
@plano('V01d')
def _(t,D):
    k=S(.35,1.7,t); q=S(.25,1.3,t)
    def cp(o): a=frase(o,'Jacobus de Tepenec',.245,1.045,.043,'meddon'); n=lee_ruido(o.x,o.y,700.); return [(a*np.clip(1.3-n*.8,.2,1)*(.04+.90*k),(.10,.02,.22))]
    return pagina(Y(2),t,D,[(0,.50,1.00,.72,-.38,.10,.03),(1,.50,1.08,.60,-.33,-.03,0)],[(0,.36,1.06,.22,1.),(1,.52,1.09,.20,1.)],1.0-.25*q,col=tuple(mz(x,y,q) for x,y in zip((1.,.62,.31),(.30,.13,1.05))),amb=(.006,.004,.020),capas=cp,ap=.6)
@plano('V01e')
def _(t,D):
    b=tw('V01e','Como si')
    return pagina(Y(205),t,D,[(0,.52,.40,1.05,-.34,.12),(.45,.50,.22,.66,-.36,.02),(1,.40,.205,.34,-.40,-.10)],[(0,.50,.30,.34),(.5,.48,.20,.20),(1,.34,.20,.13)],1.0,som=lambda o:pluma_s(o,.30+.24*S(b-.2,D+.5,t),.225+.004*math.sin(t*7),-.95,.34,.85*S(b-.7,b+.3,t)),ap=.7)
@plano('V01f')
def _(t,D):
    n=len(cajas('carta1665')); r=np.random.default_rng(4); b=tw('V01f','Un anciano'); lib=[c[0] for c in cajas('carta1665')].index('libro'); o=[i for i in range(n) if i!=lib]; T=[None]*n
    for j,i in enumerate(r.permutation(o)): T[i]=b+.5+j*(D+.6-b)/len(o)
    return escena('carta',t,D,[(0,.47,.50,1.16,-.012,0,0,-.004),(1,.505,.60,1.42,.016,.004,0,.004)],dict(vela=1.,frio=.8),1.45,pinta=carta_pinta('carta1665',T,t,.7))
@plano('V01g')
def _(t,D):
    n=len(cajas('carta1665')); lib=[c[0] for c in cajas('carta1665')].index('libro'); b=tw('V01g','¿Han'); T=[-9 if i!=lib else None for i in range(n)]
    return escena('carta',t,D,[(0,.505,.60,1.42,.016,.004,0,.004),(1,.60,.76,2.15,.030,.010,0,.008)],dict(vela=1-.35*S(b,D,t),frio=.8),1.45,pinta=carta_pinta('carta1665',T,t,.7,lib,S(b,b+.9,t)*.8))
@plano('V01i')
def _(t,D):
    b=tw('V01i','en lo que'); k=S(b-.2,D-.2,t)
    def qu(o): g=grietas(o.x,o.y,150.,3); g2=grietas(o.x+.37,o.y,420.,5); w=.030+.16*k; return 1-k*np.clip(np.maximum(1-sm(w*.5,w,g),.75*(1-sm(w*.4,w*.9,g2))),0,1)
    return pagina('194',t,D,[(0,.36,.505,.30,-.50,.20,.03),(1,.302,.508,.075,-.30,-.06,-.02)],[(0,.28,.47,.14,1.),(1,.27,.49,.06,.55)],1.05,queda=qu,ap=.5,r=None)
@plano('V01j')
def _(t,D):
    b=tw('V01j','Su respuesta')
    return escena('sobre1',t,D,[(0,.50,.46,1.12,.014,0,0,.005),(1,.47,.585,1.95,-.018,.006,0,-.006)],dict(vela=1-.25*S(b,D,t),frio=.9),1.45)
@plano('V01k')
def _(t,D):
    b=tw('V01k','Y entonces')
    return escena('cerrado',t,D,[(0,.50,.47,1.06,.02,0,0,.004),(b/D,.52,.52,1.25,0,.004,0,0),(1,.54,.56,1.38,-.012,.006,0,-.003)],dict(vela=1-S(b+.3,b+.9,t),frio=1.+.9*S(b+.3,b+1.6,t)),1.5,vida=1-S(b+.2,b+.5,t),humo=(0,b+.45))
