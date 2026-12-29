from esp import *; from parte_03 import HA,NEG; from parte_01 import carta_pinta
NOC=dict(col=(.42,.56,.95),amb=(.012,.020,.042))
def ventana(o,f=1.): # una sola ventana encendida en la ciudad
    r=np.hypot((o.x-.4015)*1.0,(o.y-.3085)); return (np.exp(-(r/.0022)**2)*3.2+np.exp(-(r/.010)**2)*.35)[...,None]*np.array((1.,.42,.10),f32)*f
def praga(t,D,K,f=1.,z=.42): return pagina(IA+'BO_120.jpg',t,D,K,[(0,.30,.18,.30,z),(1,.42,.20,.26,z)],1.1,glow=lambda o:ventana(o,f),ap=.8,**NOC)
@plano('V04a')
def _(t,D):
    a=tw('V04a','Georg'); b=tw('V04a','y tiene'); 
    im=cortes(t,[(0,lambda t:praga(t,b,[(0,.30,.36,.62,-.62,-.25,.03),(1,.40,.315,.16,-.36,.05,0)])),(b,lambda t:escena('estante',t-b,D-b,[(0,.52,.50,1.0,-.02,0,0,0),(1,.50,.50,1.22,.02,0,0,0)],dict(vela=1.,frio=.7),1.5))],.8)
    return rotulo(im,'PRAGA, HACIA 1637',.5,.84,84,S(.5,1.3,t)*(1-S(b-1.2,b-.5,t)),esp=10)
@plano('V04b')
def _(t,D):
    a=tw('V04b','haciéndole'); 
    return escena('estante',t,D,[(0,.50,.50,1.22,.02,0,0,0),(1,.505,.52,2.0,-.02,.005,0,.006)],dict(vela=1-.45*S(a,D,t),frio=.7),1.5)
@plano('V04c')
def _(t,D):
    a=tw('V04c','Dice que'); b=tw('V04c','Baresch le')
    return cortes(t,[(0,lambda t:pagina(IA+'CO_10.jpg',t,a+.3,[(0,.50,.92,.70,-.50,.20,.03),(1,.41,.60,.42,-.30,-.04,0)],[(0,.40,.80,.26),(1,.34,.52,.22)],1.15,ap=.9)),
     (a,lambda t:pagina(IA+'OE_474.jpg',t-a,b-a+.3,[(0,.45,.42,.60,-.52,-.20,.04),(1,.52,.62,.50,-.44,.12,-.02)],[(0,.40,.40,.18,.8),(1,.55,.62,.17,.8)],1.0,ap=.9)),
     (b,lambda t:pagina('194',t-b,D-b,[(0,.36,.24,.40,-.50,.12,.02),(1,.52,.29,.46,-.44,-.06,0)],[(0,.34,.22,.18),(1,.56,.28,.20)],1.15,queda=lambda o:__import__('parte_03').letras('194',5+(t-b+.6)*1.7)(o),som=lambda o:pluma_s(o,.085+.845*(((t-b+.6)*1.7)%1),R194[min(5+int((t-b+.6)*1.7),40)]+.01,-.95,.45,.8),ap=.7))],.6)
@plano('V04d')
def _(t,D): return escena('claustro',t,D,[(0,.50,.52,1.06,0,0,.0,0),(1,.50,.50,1.34,0,.006,.02,0)],dict(luna=1.,vela=.9),1.7,vi=1.)
@plano('V04e')
def _(t,D):
    a=tw('V04e','Supone'); b=tw('V04e','Pide, por'); n=len(cajas('carta1639')); C=cajas('carta1639'); T=[ -9 if c[2]<.70 else a-1.4+.16*i if c[2]<1. and False else None for i,c in enumerate(C)]
    ks=[i for i,c in enumerate(C) if c[0] in('medicina.',)]; ps=[i for i,c in enumerate(C) if c[0] in('una','sola','pista.')]
    def ti(o): d=lee('carta1639_d.png',o.x,o.y,True); return [(np.isin(d,[i+1 for i in ks])*S(a+.8,a+1.4,t).__float__()*1.,(.75,.05,.02)),(np.isin(d,[i+1 for i in ps])*S(b+1.,b+1.6,t).__float__()*1.,(.75,.05,.02))]
    return pagina(TX+'carta1639.png',t,D,[(0,.50,.32,.98,-.50,-.18,.03),(a/D,.50,.56,.92,-.42,.02,0),(1,.47,.72,.88,-.34,.08,-.01)],[(0,.40,.26,.26),(a/D,.42,.56,.26),(1,.50,.80,.22)],1.1,capas=lambda o:[(x.astype(f32)*(lee('carta1639_i.png',o.x,o.y).astype(f32)/255),c) for x,c in ti(o)],ap=.8)
@plano('V04f')
def _(t,D):
    a=tw('V04f','Kircher ya'); b=tw('V04f','no había')
    im=vuelo(t,[dict(f='carta1639.png',p=(-.62-.25*S(a-.5,a+.8,t),.05,2.3+.5*S(a-.5,a+.8,t)),h=1.75,r=(0,.22,-.05),b=1-.55*S(a,a+1.,t)),dict(f='kircher1639.png',p=(.95-.55*S(a-.6,a+1.1,t),.10-.05*t/D,2.9-1.15*S(a-.6,a+1.1,t)),h=1.75,r=(0,-.30+.22*S(a-.6,a+1.1,t),.04),b=.35+.75*S(a-.3,a+.9,t))],(-.35+.35*S(0,D,t),-.05,-.35+.35*t/D),(.05+.25*S(a-.5,b,t),.06+.06*S(b,D,t),2.2),(.1,-.4,.55),1.5,fo=1.5)
    return im
@plano('V04g')
def _(t,D):
    a=tw('V04g','solo abandonó'); b=tw('V04g','cuando abandonó'); f=1-S(b+.9,b+1.5,t)
    return praga(t,D,[(0,.44,.33,.34,-.44,.16,.02),(a/D,.402,.310,.10,-.30,.02,0),(1,.402,.308,.075,-.26,-.05,0)],f,.42-.18*S(b+.9,b+1.8,t))
