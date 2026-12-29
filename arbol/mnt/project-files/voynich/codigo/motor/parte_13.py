from esp import *; from esp import _pir; from parte_03 import HA,NEG; from parte_01 import ESP,cj,RO,carta_pinta; from parte_05 import praga
@plano('V11a')
def _(t,D):
    a=tw('V11a','El último'); b=tw('V11a','No lo vendió')
    return escena('vitrina',t,D,[(0,.60,.30,1.75,-.02,-.004,0,0),(a/D,.50,.45,1.15,0,0,0,0),(1,.66,.70,1.85,.02,.004,0,0)],dict(torre=1.-.55*S(b,D,t),foco=1.1,frio=.8),1.6)
@plano('V11b')
def _(t,D):
    a=tw('V11b','Primero por'); b=tw('V11b','Luego por'); c=tw('V11b','Nada de'); q=S(b,b+.5,t)*(1-S(c+.8,D,t))
    im=vuelo(t,[dict(f='tit4.png',p=(-.05+.55*S(b-.4,b+.9,t),.02+.3*(1-ease(t/1.6)),1.9+1.6*(1-ease(t/1.6))+.6*S(b-.4,b+.9,t)),h=1.12,r=(-.05,-.10-.25*S(b-.4,b+.9,t),.02),b=1.05*(1-.75*S(c,D,t))),dict(f='tit2.png',p=(-1.25,.35,3.3),h=1.1,r=(0,.3,.15),b=.55*S(a-.2,a+.5,t)*(1-.8*S(c,D,t))+.1),dict(f=Y(194),p=(-.62-.9*(1-S(b-.4,b+.9,t)),.02,2.0),h=1.5,r=(0,.25,-.03),b=.9*S(b-.4,b+.6,t)*(1-.75*S(c,D,t)),t=(.45,.70,1.5))],(-.25+.45*t/D,-.03,-.35+.35*t/D),(0,0,2.),(-.3,-.4,.7),1.5,fo=1.55)
    return im
@plano('V11c')
def _(t,D):
    a=tw('V11c','Baresch'); b=tw('V11c','Lo único'); return escena('objetos',t,D,[(0,.28,.52,1.55,-.03,0,0,-.004),(b/D,.66,.52,1.45,.02,.004,0,.003),(1,.50,.49,1.03,0,0,0,0)],dict(vela=1.,frio=.8),1.5)
@plano('V11d')
def _(t,D):
    a=tw('V11d','Newbold'); T=[None]*len(cajas('carta1665')); C=[c[0] for c in cajas('carta1665')]; lib=C.index('libro'); r=np.random.default_rng(4); o=[i for i in range(len(C)) if i!=lib]
    for j,i in enumerate(r.permutation(o)): T[i]=-.5+j*(a+.4)/len(o)
    return cortes(t,[(0,lambda t:escena('carta',t,a+.3,[(0,.50,.60,1.30,.01,0,0,.002),(1,.57,.72,1.9,.02,.006,0,.005)],dict(vela=1.,frio=.8),1.45,pinta=carta_pinta('carta1665',T,t,.7,lib,.6*S(1.5,a,t)))),(a,lambda t:escena('lupa',t-a,D-a,[(0,.50,.48,1.30,0,0,0,0),(1,.52,.50,2.3,.02,.005,0,.008)],dict(vela=1-.3*S(1,D-a,t-a),frio=.8),1.45))],.7)
@plano('V11e')
def _(t,D):
    a=tw('V11e','que no soportamos'); k=S(a-.8,D-1.,t)
    return pagina('194',t,D,[(0,.50,.52,.80,-.46,-.14,.02),(1,.52,.66,1.24,-.22,.06,0)],[(0,.46,.50,.32,1.),(1,.52,.64,.48,.9)],1.1,queda=lambda o:1-np.clip((k*1.5-lee_ruido(o.x,o.y,200.,8)*.5-.55*np.hypot(o.x-.52,o.y-.66))*5,0,1),rel=0. if 0 else 1.,ap=.7)
@plano('M13a')
def _(t,D):
    a=tw('M13a','Marci esperó'); b=tw('M13a','Y de lo que'); c=tw('M13a','hay una palabra'); T=[c+.08*i for i in range(5)]
    A=lambda t:praga(t,a+.4,[(0,.408,.312,.11,-.34,.06,.01),(1,.402,.308,.085,-.26,-.04,0)],1-S(a-.9,a-.35,t),.42)
    B_=lambda t:escena('carta',t-a,b-a+.4,[(0,.46,.42,1.55,0,0,0,0),(1,.50,.55,1.25,.01,0,0,0)],dict(vela=1-.6*S(1.,b-a,t-a),frio=.8),1.45,pinta=carta_pinta('carta1665',[-9]*len(cajas('carta1665')),0))
    C_=lambda t:pagina('134',t-b,D-b,[(0,.62,.50,.92,-.42,.14,.02),(1,.80,.40,.46,-.32,-.04,-.01)],[(0,.60,.48,.36,.9),(1,.86,.40,.22,.9)],1.1,tinte=lambda o:[(cj(o,q)*S(z,z+.5,t),RO) for q,z in zip(ESP,T)],som=lambda o:focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.08,S(z-.2,z+.6,t)) for q,z in zip(ESP,T)],.88*S(c-1.2,c+.6,t)),ap=.7)
    return cortes(t,[(0,A),(a-.1,B_),(b,C_)],.8)
@plano('M13b')
def _(t,D):
    k=S(.3,D-.3,t); return escena('cinco',t,D,[(0,.50,.56,1.20,0,.004,0,0),(1,.50,.60,1.62,0,.010,0,0)],{'v2':1.1*(1-.88*S(D-1.0,D-.1,t)),'v0':.0,'v1':.0,'v3':.0,'v4':.0,'frio':.55},1.5,vida=[1e-3,1e-3,1-S(D-.9,D-.5,t),1e-3,1e-3],humo=[(2,D-.7)])
@plano('M13c')
def _(t,D): # negro; la palabra se escribe sola en la única zona con luz
    e=tw('M13c','Espera'); x0,y0,x1,y1=ESP[0]; h=(x1-x0)/ancho('espera',1.); k=S(e-.1,e+.5,t); out=S(e+2.2,e+3.4,t)
    def gl(o): a=frase(o,'espera',x0-.002,y0+.0142-1.72*h,h*1.04,fr=np.clip((t-e+.12)/.8,0,1)); return (a*.85+up(B(a[::4,::4],6))*.9)[...,None]*np.array(ROJO,f32)*(1-.0*out)
    return pagina('134',t,max(D,3.),[(0,.905,.396,.215,-.26,-.05,-.01),(1,.905,.396,.175,-.22,-.03,0)],[(0,.92,.40,.10,.42),(1,.92,.40,.09,.30)],1.05,queda=lambda o:(1-k*cj(o,ESP[0]))*1.,glow=gl,som=lambda o:np.maximum(focos(o,[((x0+x1)/2,(y0+y1)/2,.07,1.)],.95),out*1.0*np.ones((H,W),f32)),ap=.4,pol=.1)
