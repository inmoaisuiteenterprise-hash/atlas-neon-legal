from esp import *
HA='homemade-apple'; NEG=(.09,.05,.03)
PAP=TX+'carta1665_l.png'
@functools.lru_cache(4)
def tiempo_letra(n,x0,x1,asp): # a qué renglón+posición pertenece cada trazo del folio (para que se escriba letra a letra)
    p=pag(n); s=min(1,1600/p.w); k=cv2.resize(p.ink,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)>60; c,l,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))); w=k.shape[1]; R=np.array(R194); T=np.zeros(c,f32)
    for i in range(1,c):
        x,y,a,b,_=st[i]; yc=(y+min(b,.022*w)*.75)/w if b>.03*w else (y+b*.55)/w; T[i]=np.argmin(abs(R-yc))+np.clip((x/w-x0)/(x1-x0),0,.999)
    m=T[l]; d=cv2.dilate(m.astype(f32),np.ones((15,15),np.uint8)); return np.where(l>0,m,d),w
def letras(n,k,x0=.085,x1=.93):
    T,w=tiempo_letra(n,x0,x1,0)
    def f(o): v=cv2.remap(T,(o.x*w).astype(f32),(o.y*w).astype(f32),0); return np.clip((k-v)*30,0,1)
    return f
@plano('V03a')
def _(t,D):
    a=tw('V03a','casi siempre'); b=tw('V03a','Pero solo'); 
    def cp(o): i=lee('hueco_i.png',o.x,o.y).astype(f32)/255; e=frase(o,'e',.541,.116,.085,HA); r=frase(o,'r',.668,.301,.085,HA); q=S(a+.3,a+.9,t); z=S(a+1.1,a+1.7,t); return [(i*.93,NEG),(e*q,(.70,.05,.02)),(r*z,(.70,.05,.02))]
    return pagina(TX+'hueco_l.png',t,D,[(0,.40,.25,.98,-.50,.16,.02),(a/D,.46,.27,.90,-.42,.04,0),(1,.49,.31,.80,-.36,-.08,-.01)],[(0,.20,.20,.22,1.),(a/D,.55,.25,.24,1.),(1,.62,.32,.20,.8)],1.05,capas=cp,som=lambda o:pluma_s(o,.60+.17*S(a+.6,a+1.5,t),.235+.17*S(a+.6,a+1.5,t),-.95,.5,.8*S(a-.4,a+.3,t)*(1-S(b,b+.8,t))),ap=.7)
@plano('V03b')
def _(t,D):
    a=tw('V03b','es mucho'); n=6+2.0*t+3.2*max(t-a,0)
    return pagina('194',t,D,[(0,.30,.24,.55,-.55,-.18,.04),(1,.60,.50,.78,-.42,.10,-.01)],[(0,.25,.20,.18),(1,.60,.52,.30)],1.1,queda=letras('194',n),tinte=lambda o:[(np.clip(1-(n-letras_t(o))*1.3,0,1)*(n>letras_t(o)),(.85,.07,.02))],ap=.8)
def letras_t(o): T,w=tiempo_letra('194',.085,.93,0); return cv2.remap(T,(o.x*w).astype(f32),(o.y*w).astype(f32),0)
from parte_01 import CUA,ESP,cj,RO,ORO
@plano('V03c')
def _(t,D):
    a=tw('V03c','A veces'); b=tw('V03c','Y al lado'); T=[.9,1.25,a,a+.4]; f=[S(z,z+.3,t) for z in T]; g=S(b,b+.5,t); k=S(.2,1.2,t)*.82; q=(.392,.374,.468,.397)
    L=lambda o:[((x[0]+x[2])/2,(x[1]+x[3])/2,.075,z) for x,z in zip(CUA,f)]
    return pagina('134',t,D,[(0,.40,.44,.62,-.46,-.16,.03),(a/D,.55,.41,.50,-.40,-.02,0),(1,.72,.395,.38,-.34,.08,-.02)],[(0,.40,.44,.26),(1,.70,.39,.24)],1.2,tinte=lambda o:[(cj(o,x)*z,RO) for x,z in zip(CUA,f)]+[(cj(o,(.768,.383,.845,.405))*g,(.95,.42,.05))],som=lambda o:focos(o,L(o)+[(.81,.394,.075,g)],k),ap=.7)
@plano('M03a')
def _(t,D):
    a=tw('M03a','Y no vuelven')
    def pos(i,u): t0=(u[3]*.5+.5)*(D-1.2)-.2; k=t-t0; al=S(0,.25,k)*(1-S(.7,1.7,k)); return u[0]*3.0,u[1]*1.5-.10*k,u[2]*2.6+3.0,al*1.7
    return revela(humo_f(t,f=.9)+nube(t,200,(.5*math.sin(t*.2),0,-1.6+.32*t),(0,0,3),pos,5,h=.20)*.75+nube(t,1,(0,0,-1),(0,0,3),lambda i,u:(0,0,2.2,0)),1.1,1.)
@plano('M03b')
def _(t,D):
    a=tw('M03b','Diecisiete'); b=tw('M03b','Cuando se'); c=tw('M03b','Cuatro veces'); d=tw('M03b','Como quien cuenta'); e=tw('M03b','O como quien reza'); cx,cy,R0=.575,.477,.303
    w=-1.9+ (2*math.pi)*(S(a-.5,b,t)*.25+S(b,c+1.6,t)*.75)+.05*t
    def som(o):
        g=np.arctan2(o.y-cy,o.x-cx); r=np.hypot(o.x-cx,o.y-cy); dd=np.mod(w-g,2*math.pi); an=np.exp(-((r-R0)/.030)**2)*np.clip(1.15-dd/(math.pi*1.1),0,1)*sm(0.,.30,dd); an=np.maximum(an,np.exp(-((r-R0)/.034)**2)*S(c+1.4,d+.5,t)*.75); ce=np.exp(-(r/.20)**4)*S(d,e+.6,t); return S(a-.6,a+.5,t)*.90*(1-np.clip(an+ce,0,1))
    return pagina(Y(113),t,D,[(0,.52,.80,1.0,-.52,-.25,.05),(a/D,.40,.34,.44,-.55,-.30,.35),(b/D,.76,.40,.44,-.50,.25,.15),(c/D,.62,.52,.70,-.40,.10,.05),(d/D,.575,.485,.60,-.30,0,-.10),(1,.575,.47,.40,-.22,-.05,-.38)],[(0,.45,.60,.34),(a/D,.45,.34,.26),(b/D,.75,.42,.26),(c/D,.60,.50,.34),(1,.575,.47,.22)],1.25,som=som,ap=.8)
@plano('V03d')
def _(t,D):
    L=[(tw('V03d',x),y) for x,y in(('la puerta, la puerta, la h',.085),)]; T=[tw('V03d','la puerta'),tw('V03d','la puerta, la huerta'),tw('V03d','la huerta'),tw('V03d','la puerta.')]; YY_=[.085,.22,.355,.49]
    def cp(o): return [(frase(o,['la puerta','la puerta','la huerta','la puerta'][i],.28,YY_[i],.075,HA,fr=np.clip((t-T[i]+.1)/.95,0,1)),(.70,.05,.02) if i==2 else NEG) for i in range(4) if t>T[i]-.1]
    i=max([j for j in range(4) if t>T[j]-.25],default=0); k=np.clip((t-T[i]+.1)/.95,0,1)
    return pagina(TX+'puerta_l.png',t,D,[(0,.44,.17,.62,-.46,-.16,.03),(.6,.49,.32,.86,-.38,.04,0),(1,.50,.345,.96,-.32,.10,-.01)],[(0,.36,.14,.18,1.),(.6,.50,.38,.22,1.),(1,.50,.48,.28,1.)],1.05,capas=cp,som=lambda o:pluma_s(o,.30+.36*k,YY_[i]+.055,-.95,.5,.8*(1-S(T[3]+1.,T[3]+1.8,t))),ap=.7)
@plano('V03e')
def _(t,D):
    a=tw('V03e','Pero las cinco'); P_=[139,141,194,121,64]; k=S(a-1.2,a+1.6,t); H=[]
    for i,n in enumerate(P_):
        x=(i-2)*.95; z=2.2+.55*math.cos(i*1.9)*(1-k); H.append(dict(f=Y(n),p=(x*(1+.25*(1-k)),.10*math.sin(i*2.3)*(1-k)+.02*math.sin(t*.8+i),z+.16*abs(i-2)*k),h=1.18,r=(.10*math.sin(i)*(1-k),(-.5*math.sin(i*1.7)*(1-k)-.16*(i-2)*k),.12*math.sin(i*3)*(1-k)),b=.55+.6*S(a+i*.22,a+.5+i*.22,t)))
    return vuelo(t,H,(-1.7+2.2*S(0,D,t),-.12,.15-.55*S(a,D,t)),(-.7+.9*S(0,D,t),.0,2.2),(-.8+1.6*S(a-.5,D,t),-.35,.75),1.5,fo=1.45,alc=1.9)
