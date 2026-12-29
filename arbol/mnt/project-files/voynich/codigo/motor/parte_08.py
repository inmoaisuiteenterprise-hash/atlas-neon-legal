from esp import *; from parte_03 import HA,NEG
from parte_06 import RJ
@plano('V07a')
def _(t,D):
    a=tw('V07a','Unos meses'); b=tw('V07a','Que se abriera')
    im=cortes(t,[(0,lambda t:escena('cerrado',t,a+.4,[(0,.50,.50,1.12,.01,0,0,0),(1,.52,.54,1.35,-.01,0,0,0)],dict(vela=1-.98*S(1.,1.8,t),frio=.9+.8*S(1.,3.,t)),1.5,vida=1-S(.9,1.2,t),humo=(0,1.15))),
     (a,lambda t:pagina(TX+'ethel.png',t-a,b-a+.8,[(0,.40,.24,.80,-.50,-.16,.03),(1,.50,.33,.96,-.38,.06,0)],[(0,.32,.22,.22,1.),(1,.52,.34,.26,1.)],1.0,queda=None,som=lambda o:pluma_s(o,.20+.70*(((t-a)/2.3)%1),.30+.18*(t-a>2.3),-.95,.5,.8*(1-S(b-a-.6,b-a,t-a))),ap=.7)),
     (b-.0,lambda t:escena('sobre1',t-b,D-b,[(0,.48,.52,1.55,-.01,0,0,0),(1,.50,.48,1.10,.01,0,0,0)],dict(vela=1.,frio=.9),1.45))],.7)
    return rotulo(im,'1930',.5,.20,150,S(.2,.9,t)*(1-S(a-1.1,a-.4,t)),esp=22)
@plano('V07b')
def _(t,D):
    a=tw('V07b','Tardó'); k=S(a+.2,D-.5,t); n=int(round(1930+30*k))
    im=escena('cajon',t,D,[(0,.52,.55,1.70,.02,0,0,.004),(a/D,.50,.50,1.22,0,0,0,0),(1,.50,.48,1.05,-.01,0,0,0)],dict(vela=1-.72*S(a-.3,a+.8,t)+.55*S(D-.7,D-.1,t),frio=.8),1.55)
    return rotulo(im,str(n),.5,.20,150,S(a-.4,a+.3,t),esp=22)
@plano('V07c')
def _(t,D): return escena('sobre2',t,D,[(0,.42,.52,1.45,-.03,0,0,-.004),(1,.60,.47,1.32,.02,0,0,.004)],dict(vela=1.,frio=.9),1.45)
@functools.lru_cache(8)
def _mono(c,s=64):
    from PIL import Image,ImageDraw,ImageFont; F=ImageFont.truetype('/tmp/voy/fu/KodeMono-SemiBold.ttf',s); i=Image.new('L',(s,int(s*1.3)),0); ImageDraw.Draw(i).text((s*.18,0),c,255,F); return np.asarray(i).astype(f32)/255
@functools.lru_cache(1)
def _alf(): return np.stack([_mono.__wrapped__(c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '])
def panel(t,T0,T1,sem=2): # muro de letras: cada columna gira y se para al dar con la buena
    A=_alf(); M=['LA CLAVE DE JAPON','ESTABA ROTA ANTES','DE LA GUERRA     ']; gh,gw=A.shape[1:]; r=np.random.default_rng(sem); f,cN=9,24; I=np.zeros((f*gh,cN*gw),f32); C=np.zeros((f*gh,cN*gw),f32); PAR=T0+(T1-T0)*r.permutation(cN)/cN; 
    for i in range(f):
        for j in range(cN):
            w=M[i-3][j-3] if 3<=i<6 and 3<=j<20 else None; e=t>PAR[j]; k=(ord(w)-65 if w!=' ' else 26) if (w is not None and e) else int((r.integers(0,26)+math.floor((t if not e else PAR[j])*(9+(i*7+j*3)%6)))%26); q=1. if w is not None and e else .30 if not e else .10; I[i*gh:(i+1)*gh,j*gw:(j+1)*gw]=A[k]*q; C[i*gh:(i+1)*gh,j*gw:(j+1)*gw]=1. if (w is not None and e) else 0
    return I,C
@plano('V07d')
def _(t,D):
    a=tw('V07d','Si alguien'); I,C=panel(t,.8,a-.6); h,w=I.shape; g=.30-.45*t/D; k=1.18+.25*S(0,D,t); c,s=math.cos(g),math.sin(g); F=1500.; P_=[]
    for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)): z=2300/k+x*s+y*.10; P_.append((x*c/z*F+W/2,y/z*F+H/2))
    T=cv2.getPerspectiveTransform(np.array([(0,0),(w,0),(w,h),(0,h)],f32),np.array(P_,f32)); i=cv2.warpPerspective(I,T,(W,H),flags=1); e=cv2.warpPerspective(C,T,(W,H),flags=1); L=i[...,None]*(np.array((.42,.62,.95),f32)*(1-e[...,None])*.8+e[...,None]*np.array((1.,.50,.14),f32)*1.25); hz=up3(cv2.resize(B(cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA),7),(W//4,H//4)))
    return revela((humo_f(t,f=1.4)+L*.85+hz*.55)*(1-.6*S(a+1.4,D,t)),1.,1.)
@plano('V07e')
def _(t,D):
    a=tw('V07e','Le dedicaron'); b=tw('V07e','No tradujeron'); N=[194,193,136,195,182,177,203,204,184,121,141,135]; q=S(b,b+1.2,t); H=[]
    for i,n in enumerate(N): x=((i*37)%12-5.5)*.52; y=(((i*5)%4)-1.5)*.62; z=2.+((i*7)%5)*.42; H.append(dict(f=Y(n),p=(x,y+.03*math.sin(t*.7+i),z),h=.95,r=(-.12+.1*math.sin(i*2.),.25*math.sin(i*1.3),.16*math.sin(i*4.1)),b=(.35+.8*S(.15*i,.15*i+.6,t))*(1-.92*S(b+.10*((i*5)%12),b+.5+.10*((i*5)%12),t))))
    im=vuelo(t,H,(-.7+1.3*t/D,.15-.25*t/D,-.7+.3*t/D),(.1*t/D,0,2.4),(-.6+1.1*t/D,-.5,.9),1.5,fo=1.45,alc=1.9)
    return rotulo(im,'1944',.5,.20,150,S(.2,.9,t)*(1-S(a-.9,a-.2,t)),esp=22)
@plano('V07f')
def _(t,D):
    a=tw('V07f','con las letras'); b=tw('V07f','Y dejó')
    def mu(o): q=1-S(a-.2,a+1.2,t); n=ruido(1024,5,4); X=np.floor(o.x*620+t*26).astype(int)&1023; Z=np.floor(o.y*620-t*19).astype(int)&1023; q=S(a-.8,a,t)*q; return (n[Z,X]-.5)*.07*q,(n[X,Z]-.5)*.07*q
    return cortes(t,[(0,lambda t:pagina(TX+'anagrama.png',t,b+.3,[(0,.46,.60,.90,-.62,-.18,.03),(a/D,.44,.32,.80,-.44,.02,0),(1,.46,.30,.90,-.36,.08,-.01)],[(0,.40,.50,.24,.8),(.4,.40,.28,.24,1.),(1,.48,.30,.28,1.)],1.05,mueve=mu,ap=.8)),
     (b,lambda t:escena('sobre2',t-b,D-b,[(0,.62,.46,1.30,.02,0,0,.004),(1,.64,.45,1.75,-.01,0,0,0)],dict(vela=1-.3*S(0,D-b,t-b),frio=.9),1.45))],.7)
@plano('V07g')
def _(t,D):
    a=tw('V07g','Decía que'); n=len(cajas('friedman')); T=[a-.2+i*(D-a-.4)/n for i in range(n)]
    return pagina(TX+'friedman_l.png',t,D,[(0,.42,.24,.72,-.52,-.16,.03),(1,.47,.32,.88,-.36,.08,-.01)],[(0,.28,.22,.20,1.),(1,.50,.32,.28,1.)],1.05,capas=lambda o:[tecla('friedman',T,t,.18,o)],ap=.7) if a<=t+99 else None
@plano('V07h')
def _(t,D):
    a=tw('V07h','dejó en aquel'); return escena('sobre2',t,D,[(0,.60,.46,1.55,.02,0,0,.004),(1,.50,.50,1.05,-.02,0,0,0)],dict(vela=1-.55*S(a,D,t),frio=.9+.3*S(a,D,t)),1.45)
@plano('M08a')
def _(t,D):
    a=tw('M08a','Lo llamó'); b=tw('M08a','Y tampoco'); C=cajas('nsa'); n=len(C); z=[i for i,c in enumerate(C) if c[0] in('UN','ENIGMA','ELEGANTE')]; T=[-9]*n
    for j,i in enumerate(z): T[i]=a+.35*j
    def ti(o): d=lee('nsa_d.png',o.x,o.y,True); return [(np.isin(d,[i+1 for i in z]).astype(f32)*S(a+1.,a+1.6,t)*(lee('nsa_i.png',o.x,o.y).astype(f32)/255),RJ)]
    return pagina(TX+'nsa_l.png',t,D,[(0,.52,.24,.70,-.56,-.20,.03),(a/D,.50,.48,.96,-.44,.04,0),(b/D,.50,.66,.72,-.36,-.04,0),(1,.50,.62,1.05,-.34,.08,-.01)],[(0,.40,.22,.24),(a/D,.44,.46,.30),(b/D,.48,.62,.24),(1,.52,.60,.24,.35)],1.1,capas=lambda o:[tecla('nsa',T,t,.25,o)]+ti(o),ap=.8)
