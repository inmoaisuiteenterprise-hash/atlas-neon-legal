from esp import *; from parte_03 import HA,NEG; from parte_01 import carta_pinta; from parte_05 import praga,NOC
RJ=(.78,.05,.02)
def pal_rojo(n,o,W_,f): d=lee(n+'_d.png',o.x,o.y,True); C=cajas(n); return (np.isin(d,[i+1 for i,c in enumerate(C) if c[0].strip('.,:') in W_]).astype(f32)*f*(lee(n+'_i.png',o.x,o.y).astype(f32)/255),RJ)
@plano('V05a')
def _(t,D):
    a=tw('V05a','Hereda el'); b=tw('V05a','Y con él')
    return cortes(t,[(0,lambda t:praga(t,a+.3,[(0,.66,.36,.50,-.56,-.25,.03),(1,.50,.33,.30,-.42,.05,0)],0.,.45)),(a,lambda t:escena('cerrado',t-a,D-a,[(0,.52,.55,1.45,.02,0,0,.004),(1,.50,.50,1.12,-.012,0,0,0)],dict(vela=.35+.75*S(0,1.1,t-a),frio=.9),1.5,vida=S(.0,.5,t-a)))],.7)
@plano('V05b')
def _(t,D):
    a=tw('V05b','Le dice')
    return pagina(TX+'marci1665.png',t,D,[(0,.50,.22,.86,-.52,-.18,.03),(a/D,.42,.52,.72,-.44,.02,0),(1,.46,.62,.86,-.38,.10,-.01)],[(0,.36,.20,.26),(a/D,.40,.50,.24),(1,.52,.62,.30)],1.1,capas=lambda o:[pal_rojo('marci1665',o,('Esfinges',),S(a+.6,a+1.3,t))],som=lambda o:pluma_s(o,.60-.2*t/D,.90-.3*t/D,-.9,.5,.5*(1-S(a,a+1.,t))),ap=.8)
@plano('V05c')
def _(t,D):
    a=tw('V05c','pagó'); b=tw('V05c','Una fortuna')
    return escena('monedas',t,D,[(0,.46,.66,1.9,-.03,.01,0,-.01),(.55,.50,.56,1.35,.01,0,0,0),(1,.50,.50,1.08,.02,0,0,0)],dict(vela=.7+.45*S(a,b,t),frio=.7),1.5)
@plano('V05d')
def _(t,D):
    a=tw('V05d','Entonces'); b=tw('V05d','Es la carta'); T=[None]*len(cajas('carta1665'))
    return cortes(t,[(0,lambda t:escena('claustro',t,a+.4,[(0,.50,.50,1.40,0,0,0,0),(1,.50,.50,1.10,0,.004,.0,0)],dict(luna=1.,vela=.7),1.7)),(a,lambda t:escena('carta',t-a,D-a,[(0,.42,.34,1.9,-.02,0,0,-.006),(1,.48,.50,1.22,.01,0,0,0)],dict(vela=1.,frio=.8),1.45,pinta=carta_pinta('carta1665',T,0)))],.8)
@plano('V05e')
def _(t,D):
    a=tw('V05e','Marci había'); b=tw('V05e','y seguía'); C=cajas('carta1665'); n=len(C); q=[i for i,c in enumerate(C) if c[0]=='Marci'][0]; r=np.random.default_rng(8); o=[i for i in range(n) if i!=q]; T=[None]*n
    for j,i in enumerate(r.permutation(o)): T[i]=a+.2+j*(b-a)/len(o)
    return escena('carta',t,D,[(0,.48,.50,1.22,.01,0,0,0),(b/D,.47,.40,1.75,-.01,.004,0,-.004),(1,.47,.375,2.1,-.02,.006,0,-.008)],dict(vela=1-.25*S(b,D,t),frio=.8),1.45,pinta=carta_pinta('carta1665',T,t,.7,q,S(b-.3,b+.6,t)*.7))
@plano('V05f')
def _(t,D):
    a=tw('V05f','No se ha'); k=S(a-.5,a,t)
    return escena('carta',t,D,[(0,.42,.30,1.55,0,0,0,0),(1,.44,.40,1.12,.02,0,0,0)],dict(vela=1-k*.985,frio=.8+.75*S(a-.3,D,t)),1.45,vida=1-S(a-.6,a-.3,t),humo=(0,a-.35),pinta=carta_pinta('carta1665',[-9]*len(cajas('carta1665')),0))
@plano('V05g')
def _(t,D):
    a=tw('V05g','sus famosas'); b=tw('V05g','también estaban'); r=np.random.default_rng(2)
    fu=lambda o,t:np.clip((S(b-.3,D-.1,t)*1.3-lee_ruido(o.x,o.y,260.,8)*.9-.12*np.abs(o.y-.7))*7,0,1) # la traducción se borra entera, también las manchas grandes
    def gl(o): n=lee_ruido(o.x,o.y,60.,8); return (np.exp(-((n-(S(b-.4,D+1.2,t)*1.1-.05))/.05)**2)*.0)[...,None]*np.array((1,.2,.05),f32)
    return cortes(t,[(0,lambda t:pagina(IA+'CO_10.jpg',t,a+.3,[(0,.42,.61,.44,-.30,.12,.02),(1,.41,.575,.26,-.26,-.06,0)],[(0,.32,.52,.20),(1,.33,.54,.14,.8)],1.1,ap=.8)),
     (a,lambda t:pagina(IA+'OE_342.jpg',t-a,D-a,[(0,.36,.80,.62,-.56,-.20,.04),(1,.50,.70,.80,-.40,.12,-.01)],[(0,.36,.76,.18,.85),(1,.52,.66,.26,.8)],1.0,queda=lambda o:1-fu(o,t)*.96,capas=lambda o:[(fu(o,t)*.97,(.66,.56,.42))],ap=.8))],.6)
@plano('V05h')
def _(t,D):
    k=S(1.,D-.6,t); return pagina(IA+'CO_10.jpg',t,D,[(0,.41,.585,.34,-.28,.08,.01),(1,.408,.560,.20,-.24,-.05,0)],[(0,.34,.55,.18,1.),(1,.36,.60,.12,.75)],1.1,som=lambda o:np.exp(-(((o.x-.405)/.075)**2+((o.y-.549)/.022)**2)**2)*.97*k,ap=.6)
def margen(o,k,f=1.): # las tres columnas en el margen derecho de la primera página
    a=lee('columnas_i.png',(o.x-.785)/.150,(o.y-.42)/.150).astype(f32)/255; n=lee_ruido(o.x,o.y,500.); return a*np.clip((k*1.7-n*.7-.25*(o.y-.42)/.45)*3,0,1)*np.clip(1.25-n*.6,.3,1)*f
@plano('V05i')
def _(t,D):
    a=tw('V05i','tomadas con'); b=tw('V05i','En el margen'); q=S(a-.2,a+1.,t); k=S(b-.2,D+.3,t)*.8
    return pagina(Y(2),t,D,[(0,.50,.60,1.0,-.40,-.16,.02),(a/D,.60,.55,.80,-.40,.05,.01),(b/D,.82,.58,.44,-.36,.10,.02),(1,.85,.60,.34,-.32,.02,.01)],[(0,.50,.50,.40),(b/D,.78,.58,.22),(1,.84,.60,.20)],1.0-.15*q,col=tuple(mz(x,y,q) for x,y in zip((1.,.62,.31),(.26,.16,1.05))),amb=(.007,.005,.022),capas=lambda o:[(margen(o,k),(.06,.01,.16))],ap=.6)
@plano('V05j')
def _(t,D):
    a=tw('V05j','Dos con'); b=tw('V05j','En medio'); f=S(b-.1,b+.6,t); g=S(a,a+.6,t)*(1-f)
    def som(o): x=(o.x-.785)/.150; c=np.exp(-((x-.5)/.17)**4); e=np.maximum(np.exp(-((x-.16)/.14)**4),np.exp(-((x-.78)/.14)**4)); return np.clip(f*(1-c)+g*(1-e),0,1)*.78
    return pagina(Y(2),t,D,[(0,.85,.56,.32,-.36,-.10,-.02),(1,.862,.72,.24,-.32,.08,.02)],[(0,.84,.54,.18),(1,.86,.72,.15)],1.0,col=(.26,.16,1.05),amb=(.007,.005,.022),capas=lambda o:[(margen(o,1.),(.06,.01,.16))],som=som,ap=.5)
@plano('V05k')
def _(t,D):
    a=tw('V05k','Y la escritura'); m=lambda im:im
    @functools.lru_cache(8)
    def _c(n): return 0
    H=[dict(f='col_uv.png',p=(.62,.02,1.75),h=1.5,r=(0,-.20,.02),b=1.3,t=(.30,.24,1.0)),dict(f='marci1665.png',p=(-.62+.9*(1-S(a-.5,a+1.,t))*-1,.02,2.1+.6*(1-S(a-.5,a+1.,t))),h=1.7,r=(0,.24,-.03),b=S(a-.6,a+.8,t)*1.05)]
    return vuelo(t,H,(.62-.62*S(a-.5,a+1.2,t),-.35+.33*S(0,a,t),.55-.60*S(a-.5,a+1.2,t)),(.62*(1-S(a-.6,a+1.2,t)),-.35+.37*S(0,a,t),2.),(.5-.5*S(a-.5,a+1.2,t),-.3,.7),1.5,fo=1.5)
@plano('V05l')
def _(t,D):
    a=tw('V05l','Pero de eso'); k=1-S(a+.2,D-.1,t)
    return pagina(Y(2),t,D,[(0,.862,.70,.26,-.34,.08,.02),(1,.82,.66,.52,-.38,-.08,.01)],[(0,.86,.70,.17),(1,.80,.62,.24)],1.0,col=tuple(mz(x,y,S(a,D,t)) for x,y in zip((.26,.16,1.05),(1.,.60,.30))),amb=(.007,.005,.022),capas=lambda o:[(margen(o,k) if k>0 else o.x*0,(.06,.01,.16))],ap=.6)
@plano('V05m')
def _(t,D):
    a=tw('V05m','Durante más'); k=S(a-.4,D,t)
    return escena('estante',t,D,[(0,.505,.52,1.8,-.01,0,0,.004),(1,.50,.50,1.05,.02,0,0,0)],dict(vela=1-.93*k,frio=.7+.35*k),1.5)
