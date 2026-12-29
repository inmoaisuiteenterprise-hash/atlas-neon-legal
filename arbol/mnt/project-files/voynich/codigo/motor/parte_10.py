from esp import *; from parte_03 import HA,NEG; from parte_09 import cj_
@plano('V09a')
def _(t,D): return escena('lupa',t,D,[(0,.42,.42,1.05,-.03,0,0,-.004),(1,.52,.52,1.9,.02,.005,0,.004)],dict(vela=1.,frio=.8),1.45)
@functools.lru_cache(64)
def _puntos(n,sem,q,g=(.14,.84,.10,.86)): # palabras encendidas en una hoja pequeña
    r=np.random.default_rng(sem); return [(r.uniform(g[0],g[1]),r.uniform(g[2],g[3]),r.uniform(.05,.09)) for _ in range(q)]
def enciende(n,q,k,col=(255,60,10),reg=(.16,.82,.10,.84)):
    def f(a):
        h,w=a.shape[:2]; m=np.zeros((h,w),f32); P_=_puntos(n,n,q,reg)
        for i,(x,y,l) in enumerate(P_): cv2.rectangle(m,(int((x-l/2)*w),int((y-.008)*h)),(int((x+l/2)*w),int((y+.008)*h)),float(np.clip(k*q-i*.8,0,1)),-1)
        m=cv2.GaussianBlur(m,(0,0),max(h/300,.8))[...,None]; g=a[...,:3].astype(f32).mean(2); tin=np.clip((cv2.GaussianBlur(g,(0,0),max(h/110,2))-g)/(9+h/90.),0,1)[...,None]; z=np.clip(m*tin*1.25,0,1); return np.dstack([np.clip(a[...,:3]*(1-z)*(1+.10*m)+z*np.array(col,f32),0,255).astype(np.uint8),a[...,3]])
    return f
@plano('V09b')
def _(t,D):
    a=tw('V09b','Hay palabras'); b=tw('V09b','y casi des'); c=tw('V09b','Como si'); k=S(a-.2,b,t); H=[]
    for i,(n,x,y,z,u) in enumerate(((144,-.60,0,2.0,1),(33,.62,0,2.0,0),(136,-1.55,-.1,3.0,1),(66,1.6,.1,3.0,0),(142,-1.0,.5,4.1,1),(48,1.0,-.5,4.1,0))):
        H.append(dict(f=Y(n),p=(x+(-.10 if x<0 else .10)*S(c,D,t),y+.02*math.sin(t*.7+i),z),h=1.55,r=(0,(.22 if x<0 else -.22),.03*(-1)**i),b=1.05*(1-(.45*S(b-.2,b+.6,t) if u==0 else 0)),**({'pinta':enciende(n,70,k)} if u else {'pinta':enciende(n,2,S(b,b+.6,t),reg=(.32,.6,.32,.6))})))
    return vuelo(t,H,(-.55+1.05*S(b-1.,c,t)-.45*S(c,D,t),-.03,-.05-.15*S(c,D,t)),(-.45+.9*S(b-1.,c,t)-.4*S(c,D,t),.0,2.),(-.5+.9*S(b-1.,c,t),-.4,.6),1.5,fo=1.5,alc=2.)
@plano('V09c')
def _(t,D):
    a=tw('V09c','La paleógrafa'); b=tw('V09c','por la forma'); c=tw('V09c','Si había')
    N=[('194',.3417,.531,.10),('134',.565,.392,.09),('141',.45,.90,.11),(Y(33),.42,.60,.11),(Y(175),.50,.53,.11)]; d=(c-a)/5; L=[(0,lambda t:escena('cinco',t,a+.3,[(0,.50,.52,1.05,0,0,0,0),(1,.50,.58,1.40,0,0,0,0)],{**{'v%d'%i:1. for i in range(5)},'frio':.5},1.4))]
    for i,(n,u,v,w) in enumerate(N): L.append((a+i*d,(lambda n,u,v,w,i:lambda t:pagina(n,t-a-i*d,d+.3,[(0,u-.02,v+.01,w*1.25,-.40,.12*(-1)**i,.02),(1,u+.01,v,w,-.30,-.05*(-1)**i,0)],[(0,u-.03,v-.03,w*.8,.9),(1,u-.01,v-.01,w*.7,.9)],1.05,ap=.5,s=i))(n,u,v,w,i)))
    L.append((c,lambda t:escena('cinco',t-c,D-c,[(0,.50,.50,1.12,0,0,0,0),(1,.50,.47,1.02,0,0,0,0)],{**{'v%d'%i:1. for i in range(5)},'frio':.5},1.4))); return cortes(t,L,.4)
@plano('V09d')
def _(t,D):
    a=tw('V09d','En una página'); b=tw('V09d','y se corta'); c=tw('V09d','Sigue'); k=ease((t-c+.2)/1.7)
    A=lambda t:pagina(Y(141),t,b+.8,[(0,.45,.62,1.0,-.42,-.16,.02),(a/D,.60,.60,.80,-.40,.0,.01),(1,.86,.555,.42,-.34,.10,.02)],[(0,.45,.55,.36),(1,.84,.54,.20)],1.1,ap=.8)
    def B_(t): # 78v y 81r, dibujo con dibujo
        g=1-k; H=[dict(f='j78.jpg',p=(-.653-.30*g,.0,2.),h=1.6,r=(0,.35*g,0),b=1.),dict(f='j81.jpg',p=(.679+.75*g,.0,2.+.8*g),h=1.6,r=(0,-.55*g,.10*g),b=.25+.75*k)]; return vuelo(t,H,(-.35*g,-.02,.45-.15*g+.75*S(c+1.2,D,t)),(-.25*g,.0+.012*S(c+1.2,D,t),2.),(-.1,-.35,.8),1.35,fo=1.45,alc=1.9)
    return cortes(t,[(0,A),(c-.5,B_)],.7)
@plano('V09e')
def _(t,D):
    a=tw('V09e','No todos'); b=tw('V09e','Pero si'); return escena('aguja',t,D,[(0,.62,.40,1.75,.03,0,0,.006),(a/D,.48,.52,1.25,0,0,0,0),(b/D,.42,.60,1.65,-.02,.004,0,-.004),(1,.50,.50,1.06,.0,0,0,0)],dict(vela=1-.55*S(b+1.,D,t),frio=.7+.3*S(b+1.,D,t)),1.5)
@plano('V09f')
def _(t,D):
    a=tw('V09f','Y todos'); Q=[tw('V09f',x) for x in('Baresch','Marci','Newbold','Friedman','habrían')]; O_=(4,0,3,1,2); v=[1.]*5
    for i,q in zip(O_,Q): v[i]=1-S(q-.05,q+.3,t)
    return escena('cinco',t,D,[(0,.50,.62,1.55,0,.01,0,0),(a/D,.50,.50,1.10,0,0,0,0),(1,.50,.48,1.02,0,0,0,0)],{**{'v%d'%i:1.05*v[i]+.02 for i in range(5)},'frio':.4+.8*(1-sum(v)/5)},1.4,vida=[max(x,1e-3) for x in v],humo=[(i,q+.1) for i,q in zip(O_,Q)])
