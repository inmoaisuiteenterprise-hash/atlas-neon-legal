from esp import *; from parte_03 import letras,HA,NEG
@plano('M04a')
def _(t,D):
    a=tw('M04a','Y esto es'); b=tw('M04a','Le di el'); k=S(b-.2,D+.4,t)
    def mu(o): n=ruido(1024,6,12); q=k*1.05; X=np.floor(o.x*500+t*9).astype(int)&1023; Z=np.floor(o.y*500).astype(int)&1023; v=np.clip(q*1.6-(o.y/1.5)*.75-.12*n[Z,X],0,1.2); return (n[Z,X]-.5)*.10*v,-(.55*v*v)
    p=pagina('194',t,D,[(0,.50,.50,1.0,-.40,.16,.02),(b/D,.50,.52,.72,-.46,.02,0),(1,.50,.72,.60,-.62,-.12,-.03)],[(0,.50,.45,.44),(b/D,.45,.50,.32),(1,.50,.62,.20,.75)],1.15,mueve=mu,queda=lambda o:1-S(.30,1.0,k)*.75,ap=.9)
    if k<=0: return p
    def pos(i,u): q=np.clip((t-b)/2.6-(u[3]*.5+.5)*.8,0,3); return u[0]*1.6,-.5+q*q*.6+u[1]*.6,1.6+u[2]*.9+q*.7,S(0,.25,q)*(1-S(1.6,2.4,q))*.8
    n=np.clip(nube(t,130,(0,0,-1.),(0,.1,2),pos,8,h=.12,col=(1,1,1))[...,0]*1.1,0,1); q=S(.35,.9,k); im=p*(1-.93*n[...,None]*(1-q)); return 1-(1-im*(1-.80*q))*(1-np.clip(n[...,None]*q*np.array((1.,.22,.07),f32)*.95,0,1))
@plano('M04b')
def _(t,D):
    a=tw('M04b','y le cambié'); b=tw('M04b','Le dije'); c=tw('M04b','La leyó'); 
    def cp(o):
        A=lee('latA_i.png',o.x,o.y).astype(f32)/255; Z=lee('latB_i.png',o.x,o.y).astype(f32)/255; d=lee('lat_d.png',o.x,o.y,True).astype(f32)/255; k=S(a,a+1.7,t)*1.1-.05; m=np.clip((k-d)*9,0,1); u=np.clip(((t-c)/.95*1.15-.05-(o.x*.12+o.y*1.10))*14,0,1); m=m*(1-u); fr=u*np.clip(1-((t-c)/.95*1.15-(o.x*.12+o.y*1.10))*2.2,0,1); return [(Z*(1-m)*.93,NEG),(A*m*.93,(.42,.05,.02)),(Z*fr,(1.,.55,.12))]
    return pagina(TX+'latin.png',t,D,[(0,.44,.32,.98,-.42,-.16,.03),(a/D,.43,.30,.86,-.38,.02,0),(c/D,.45,.34,.92,-.34,.10,-.01),(1,.47,.37,1.02,-.30,.02,0)],[(0,.30,.28,.24,1.),(a/D,.40,.25,.22,1.),(c/D,.45,.35,.24,.85),(min(.99,(c+1.)/D),.50,.38,.40,1.15),(1,.50,.38,.42,1.)],1.05,capas=cp,ap=.7)
@plano('M04c')
def _(t,D):
    E=[tw('M04c',x) for x in('En latín','En italiano','en francés','en alemán','en hebreo','Palabras sueltas')]; W_=['nada','mater','casa','fiore','nuit','fleur','haus','stern','mare','tempus','sol','libro']; C=json.load(open(TX+'pal_194.json')); r=np.random.default_rng(5); ix=[c for c in C if .31<c[0]<.60 and .36<c[1]<.63 and c[2]-c[0]>.035]; G=[(x,y) for y in(.385,.440,.495,.550,.605) for x in(.33,.50)]; G=[G[i] for i in(0,5,8,3,6,1,4,9,2,7)] # diez sitios fijos: ninguna palabra pisa a otra
    ix=[(x,y,x+.10,y+.026) for x,y in G]*3
    TT=[E[min(i//2,5)]+.45*(i%2) if i<10 else E[5]+.19*(i-10) for i in range(30)]; V=[S(z,z+.25,t)*(1-S(z+.8,z+1.5,t)) for z in TT]
    WW=['aqua','nox','acqua','luce','eau','nuit','haus','nacht','mayim','lev']+['mar','stern','casa','porta','fleur','sol','livre','erde','voce','ombra','terra','jour','vita','baum','clau','nit','voda','rosa','via','cor']
    def cp(o): return [(frase(o,WW[i],c[0],c[1]-.030,.052,'uncial-antiqua')*v,(.95,.10,.03)) for i,(c,v) in enumerate(zip(ix,V)) if v>.01]
    def qu(o):
        q=np.ones(o.x.shape,f32)
        for c,v in zip(ix,V):
            if v>.01: q=q*(1-v*.93*caja(o,c[0]-.004,c[1],max(c[2],c[0]+.09)+.004,c[3]))
        return q
    e=S(E[5]+1.5,D,t)
    return pagina('194',t,D,[(0,.44,.44,.62,-.46,-.20,.04),(.5,.52,.51,.52,-.40,.04,0),(1,.50,.53,.66,-.36,.14,-.02)],[(0,.40,.40,.22,1.),(.5,.55,.60,.26,1.),(1,.55,.68,.30,.6)],1.1,capas=cp,queda=qu,som=lambda o:focos(o,[(c[0]+.05,(c[1]+c[3])/2,.10,v) for c,v in zip(ix,V)],.82*S(E[0]-.8,E[0]+.2,t)),ap=.8)
@plano('M04d')
def _(t,D):
    a=tw('M04d','no sabía'); b=S(a-.3,a+1.6,t); x=.5+.20*math.sin(t*1.05)*(1-.4*b); y=.66+.13*math.sin(t*.73+1.)
    return pagina('193',t,D,[(0,.50,.66,1.16,-.34,.12,.02),(1,.50,.70,.86,-.40,-.10,-.01)],[(0,.5,.6,.4),(1,.5,.7,.4)],1.15,som=lambda o:.95*(1-np.clip(np.exp(-(np.hypot(o.x-x,(o.y-y)*1.1)/(.16-.05*b))**2.4)*(1-.75*S(D-1.2,D,t)),0,1))*S(0,.9,t),ap=.5)
@plano('V03f')
def _(t,D):
    a=tw('V03f','Así que'); k=np.clip((t-a+.1)/(D-a+.1),0,1); w=ancho('Suscríbete',.10,HA)-.05
    return pagina(Y(205),t,D,[(0,.52,.24,.62,-.42,.12,.02),(a/D,.34,.66,.72,-.46,-.10,.02),(1,.40,.70,.80,-.38,.04,0)],[(0,.50,.22,.22,.8),(a/D,.30,.62,.20,1.),(1,.45,.68,.26,1.)],1.0,capas=lambda o:[(frase(o,'Suscríbete',.10,.62,.10,HA,fr=k)*.95,(.62,.04,.015))],som=lambda o:pluma_s(o,.115+w*k,.70,-.95,.55,.85*S(a-.8,a,t)),ap=.6)
@plano('V03g')
def _(t,D):
    a=tw('V03g','pulsa arriba'); b=tw('V03g','Ahora,'); k=S(-.1,1.5,t); g=S(a,a+.25,t)*(.6+.4*math.sin(t*5.5)**2)*(1-S(b-.6,b,t))
    def cp(o):
        s=.23; X=(o.x-.668)/s; Y_=(o.y-.50)/s; m=lee('mando_i.png',X,Y_).astype(f32)/255; m=m*np.clip((k*1.15-Y_/2.14)*9,0,1); fl=np.exp(-((X-.5)**2+(Y_-.585)**2)/.0055)
        return [(frase(o,'Suscríbete',.10,.62,.10,HA)*.95,(.62,.04,.015)),(m*.93,NEG),(m*fl*g*2,(1.,.12,.03)),(fl*.35*g,(1.,.20,.05))]
    A=lambda t:pagina(Y(205),t,b+.6,[(0,.40,.70,.80,-.38,.04,0),(.35,.48,.73,1.02,-.32,-.04,0),(1,.52,.70,.92,-.28,.06,0)],[(0,.45,.68,.26),(.4,.58,.70,.36),(1,.66,.64,.32)],1.0,capas=cp,ap=.5)
    return cortes(t,[(0,A),(b,lambda t:pagina(IA+'BO_120.jpg',t-b,D-b,[(0,.45,.36,.62,-.50,.20,.02),(1,.42,.33,.36,-.42,.02,0)],[(0,.42,.30,.40,.42),(1,.40,.32,.30,.42)],1.0,col=(.42,.56,.95),amb=(.012,.020,.042),ap=.9))],.7)
