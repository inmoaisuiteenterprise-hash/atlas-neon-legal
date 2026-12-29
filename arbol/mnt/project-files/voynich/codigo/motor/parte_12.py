from esp import *; from esp import _pir; from parte_03 import HA,NEG,letras; from parte_01 import cj,RO
@plano('V10a')
def _(t,D):
    a=tw('V10a','Quedan tres'); f=[S(a+.25*i,a+.7+.25*i,t) for i in range(3)]
    return escena('puertas',t,D,[(0,.50,.56,1.55,0,.01,0,0),(1,.50,.50,1.04,0,0,0,0)],{**{'p%d'%i:1.15*f[i] for i in range(3)},'vela':.35,'frio':.8},1.8)
@plano('V10b')
def _(t,D):
    a=tw('V10b','El periodista'); b=tw('V10b','con dados')
    return cortes(t,[(0,lambda t:escena('puertas',t,a+.4,[(0,.36,.50,1.25,0,0,0,0),(1,.20,.52,2.1,0,.006,0,0)],dict(p0=1.25,p1=.22,p2=.22,vela=.45,frio=.7),1.8)),(a,lambda t:escena('dados',t-a,D-a,[(0,.40,.40,1.10,-.03,0,0,-.004),((b-a)/(D-a),.48,.56,1.65,0,.004,0,0),(1,.58,.50,1.40,.02,0,0,.004)],dict(vela=1.,frio=.8),1.5))],.8)
@plano('V10c')
def _(t,D):
    a=tw('V10c','Y lo escondió'); k=S(a-.1,D+.2,t)
    def mu(o): n=ruido(1024,6,12); v=np.clip(k*1.5-.35*n[np.floor(o.y*500).astype(int)&1023,np.floor(o.x*500).astype(int)&1023],0,1.1); return (o.x-.5)*.10*v,-(.10*v*v)
    return pagina('194',t,D,[(0,.46,.42,.66,-.50,-.16,.03),(1,.52,.56,.92,-.38,.10,-.01)],[(0,.42,.40,.24,1.),(1,.52,.54,.30,.85)],1.1,mueve=mu,queda=lambda o:1-np.clip((k*1.4-lee_ruido(o.x,o.y,300.,8)*.8)*4,0,1)*.97,ap=.8)
@plano('V10d')
def _(t,D):
    a=tw('V10d','Cada palabra'); b=tw('V10d','y esas personas'); O_=(2,0,4,1,3); v=[1.]*5
    for j,i in enumerate(O_): v[i]=1-S(b+.35*j,b+.35+.35*j,t)
    return cortes(t,[(0,lambda t:escena('puertas',t,a+.4,[(0,.50,.50,1.25,0,0,0,0),(1,.50,.50,2.2,0,.006,0,0)],dict(p1=1.25,p0=.22,p2=.22,vela=.45,frio=.7),1.8)),(a,lambda t:escena('cinco',t-a,D-a,[(0,.50,.60,1.45,0,.008,0,0),(1,.50,.49,1.03,0,0,0,0)],{**{'v%d'%i:1.05*v[i]+.015 for i in range(5)},'frio':.4+.8*(1-sum(v)/5)},1.4,vida=[max(x,1e-3) for x in v],humo=[(i,b+.15+.35*j-a) for j,i in enumerate(O_)]))],.8)
@plano('V10e')
def _(t,D):
    a=tw('V10e','Que no diga'); return escena('puertas',t,D,[(0,.64,.50,1.25,0,0,0,0),(1,.80,.50,2.5,0,.006,0,0)],dict(p2=1.35-.75*S(a,D,t),p0=.16,p1=.16,vela=.40,frio=.6),1.85)
@plano('V10f')
def _(t,D):
    a=tw('V10f','a llenar'); b=tw('V10f','Todas con'); c=tw('V10f','Sin que')
    return escena('plumas',t,D,[(0,.24,.52,1.85,-.04,0,0,-.004),(a/D,.62,.52,1.55,.02,.004,0,0),(1,.50,.49,1.03,.0,0,0,0)],dict(vela=1-.78*S(c,D,t),frio=.7+.5*S(c,D,t)),1.5)
@plano('M12a')
def _(t,D):
    a=tw('M12a','alguien inventó'); b=tw('M12a','y se la'); c=tw('M12a','Y el secreto'); d=tw('M12a','Está en las reglas'); C=json.load(open(TX+'pal_194.json')); k=S(d-.2,d+1.4,t); q=S(c,c+1.2,t)
    def gl(o): # las reglas: por dónde empieza, por dónde termina y a qué altura va cada renglón
        i=np.clip(np.searchsorted(np.array(R194)-.012,o.y)-1,0,len(R194)-1); y=np.array(R194,f32)[i]+.006; w=np.clip((k*len(R194)*1.15-i)*.6,0,1); L=np.exp(-((o.y-y)/.0016)**2)*sm(.08,.09,o.x)*(1-sm(.955,.965,o.x))*w; v=(np.exp(-((o.x-.088)/.0018)**2)+np.exp(-((o.x-.957)/.0018)**2))*k*(o.y<1.45); return ((L*.75+v)[...,None]*1.1+up(B((L+v)[::4,::4].astype(f32),3))[...,None]*.9)*np.array((1.,.22,.06),f32)*o.m[...,None]
    A=lambda t:pagina('193',t,b+.4,[(0,.46,.32,.52,-.50,-.16,.03),(1,.54,.40,.62,-.42,.08,0)],[(0,.40,.30,.18,1.),(1,.54,.39,.22,1.)],1.1,queda=letras('193' if 0 else '194',5+max(t-a,0)*1.3) if 0 else None,som=lambda o:cabeza(o,.94-.06*t/D,.52,.34,-.35,.13,.85),ap=.7)
    B_=lambda t:escena('plumas',t-b,c-b+.4,[(0,.30,.52,1.6,-.02,0,0,0),(1,.60,.52,1.25,.02,0,0,0)],dict(vela=1.,frio=.7),1.5)
    C_=lambda t:pagina('194',t-c,D-c,[(0,.50,.44,.74,-.46,-.14,.02),(1,.52,.70,1.18,-.26,.08,-.01)],[(0,.46,.42,.30,1.),(1,.52,.68,.44,.9)],1.1,queda=lambda o:1-.90*S(d-1.2,d+1.6,t)+0*o.x,glow=gl,ap=.6)
    return cortes(t,[(0,A),(b,B_),(c,C_)],.7)
@plano('V10g')
def _(t,D):
    a=tw('V10g','La última'); b=tw('V10g','Quizá alemán')
    return pagina(Y(205),t,D,[(0,.56,.74,1.10,-.46,.18,.02),(a/D,.50,.40,.92,-.40,.04,.01),(b/D,.40,.205,.52,-.38,-.05,0),(1,.52,.20,.40,-.34,.06,0)],[(0,.52,.66,.36,.8),(a/D,.48,.36,.30,.85),(b/D,.38,.19,.18,.85),(1,.55,.19,.15,.8)],1.05,ap=.8)
@plano('V10h')
def _(t,D):
    a=tw('V10h','Cada especialista'); k=S(a-.2,D,t)
    def mu(o): n=ruido(1024,6,4); u=np.floor(o.x*360+t*13).astype(int)&1023; v=np.floor(o.y*360-t*10).astype(int)&1023; return (n[v,u]-.5)*.045*k,(n[u,v]-.5)*.030*k
    return pagina(Y(205),t,D,[(0,.46,.205,.36,-.36,.06,0),(1,.44,.215,.17,-.30,-.06,-.01)],[(0,.48,.19,.14,.8),(1,.43,.20,.08,.6)],1.05,mueve=mu,queda=lambda o:1-.75*S(D-1.6,D,t)+0*o.x,ap=.5)
@plano('V10i')
def _(t,D):
    a=tw('V10i','¿Y para'); k=S(a-.3,a+.9,t); return escena('plumas',t,D,[(0,.50,.50,1.10,0,0,0,0),(1,.50,.52,1.42,0,.004,0,0)],dict(vela=1-.93*k,frio=.6+.7*k),1.5,vida=1-S(a-.4,a-.1,t),humo=(0,a-.1))
