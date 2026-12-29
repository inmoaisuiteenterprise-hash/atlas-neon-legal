import sys
from cap08 import *
from cap08 import _c
P={}
def plano(f): P[f.__name__]=f; return f
vuelo('h10a',[(0,25600,31000,520,22600,28300,430),(1,24900,30600,500,22500,28200,430)],36,(285,12),dict(niebla=1.2,techo=420,nubes=.8,bruma=1/15000))
from jiron import jiron,columna
@plano
def H10a(t,D): # los cinco a salvo; el humo sigue ahí
    if t<3.0: k=suave(t/3.,.1); im,o=G('c009',[(0,.50,.60,1.02,.06,0,0),(1,.50,.27,1.18,-.06,0,.2)],k,.5,.4,.7,.5,.95,(.6,.64,.68),(1.08,.86,.6)); return im
    k=(t-3.)/(D-3.); im,d,c=aire('h10a',k,t,prof=True); x,y,_=pantalla(c,(22600,28350,400)); return fin(jiron(im,x+6,y+10,t*26+10,e=.62,op=.85*sm(3.1,4.3,t),luz=(.88,.86,.82),som=(.50,.51,.52)),.9)
vuelo('h10b',[(0,33900,24500,170,29800,22300,160),(1,34600,17600,210,30600,15600,160)],46,(75,20),dict(luz=1.6,nubes=.7,bruma=1/22000,olas=1.4))
@plano
def H10b(t,D): # barrido por la costa este, por el catalejo
    k=suave(t/D,.08); im=aire('h10b',k,t,gr=dict(sat=.65,exp=.92)); q=sm(.2,.9,t); R0=mz(1500,455,q); r=np.hypot(XX-W*.5-26*math.sin(t*1.3),YY-H*.5-18*math.sin(t*1.9)); im=zoom(im,mz(1.02,1.5,q),.5,.52); m=sm(R0+5,R0-7,r)[...,None]; return fin(im*m*(1-.35*sm(R0*.55,R0,r))[...,None]+np.array([.020,.017,.014],f32)*(1-m)+(np.exp(-((r-R0-10)/7)**2)*.20*q)[...,None]*np.array([.75,.55,.28],f32),.7)
vuelo('h10c',[(0,38600,8900,190,31800,13900,20),(.5,37000,9800,520,31900,14100,20),(1,35300,10500,1150,31800,14300,20)],44,(20,24),dict(luz=1.1,amb=.42,nubes=.9,bruma=1/13000,niebla=.5,techo=240,olas=1.5,cb=(.36,.41,.46)))
@plano
def H10c(t,D): # entrada en el puerto del norte: el nombre, por fin, en su roca
    k=suave(t/D,.1); im,d,c=aire('h10c',k,t,prof=True,gr=dict(sat=.55,exp=.95))
    if 'n' not in _c: _c['n']=letra_mask("SARAH'S BOSOM",300,2600,560)
    from fuego import emerge
    a=sm(2.0,3.2,t); im=emerge(im,d,c,_c['n'],(31900,14100,430),3700,a,(35300,10500),t,nie=(.44,.47,.49))
    return fin(lluvia(np.clip(im,0,1),t,.30,.25),.9)
@plano
def H10d(t,D): # lo que queda del poblado, y la frase del diario
    if t<3.3: k=suave(t/3.3,.1); im,o=F('f046',[(0,.55,.55,1.35,-.09,0,.1),(1,.40,.50,1.10,.09,0,0)],k,.4,1.2,.80); return fin(lluvia(bruma(im,o,t,.55),t,.28,.3),.9)
    k=suave((t-3.3)/(D-3.3),.1); return lee('144',[(0,.35,.62,1700,48,-14),(.55,.50,.86,1200,34,-2),(1,.55,.88,1080,28,2)],k,t,[(mz(.1,.62,ease((t-3.3)/4)),.70,300,mz(900,520,sm(4,7,t)),2.)],am=.22)
@plano
def H10e(t,D): return choza('e',t) # la casa medio derruida, en 3D completo; la cámara se detiene en el umbral: a la persona no se la ve
def choza(q,t): # fotogramas clave de Cycles + intermedios con geometría exacta; polvo en los haces de luz
    if ('ch',q) not in _c:
        if '/tmp/m/ch' not in sys.path: sys.path.append('/tmp/m/ch')
        import une_ch; _c['ch',q]=une_ch.Sec(D_+'choza/%s/'%q)
    im=_c['ch',q].hace(int(round(t*30)))[...,::-1].astype(f32)/255; im=im+(im-cv2.GaussianBlur(im,(0,0),1.1))*.45; n=cv2.resize(nube(t*12,-t*5,1.8,4),(W,H)); lu=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(gris(im)-.42,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),34),(W,H)); im=im+(lu*(.22+.55*n))[...,None]*np.array([1.,.95,.86],f32)*.55
    return rec(fin(grada(im,.86,1.16,1.10,tin=(1.02,1.,.96)),.95),t)
def piz(): # texturas de la pizarra en 1920x1080 ampliadas
    if 'z' not in _c:
        r=lambda n,f=1:cv2.imread(D_+'tex/'+n,f); a=r('pizarra0.jpg')[150:1350,30:2163]; a=cv2.resize(a,(2300,1294)).astype(f32)[...,::-1]/255; j=cv2.resize(r('pizarra_j.png',0)[150:1350,30:2163],(2300,1294)).astype(f32)/255; fr=cv2.resize(r('pizarra_f.png',0)[150:1350,30:2163],(2300,1294)).astype(f32)/255; g=cv2.resize(np.tile(ruido(1024,20,31),(2,3))[:1294,:2300],(2300,1294)); g2=cv2.resize(np.tile(ruido(1024,90,32),(2,3))[:1294,:2300],(2300,1294)); _c['z']=(a,j,fr,g,g2)
    return _c['z']
_NP={}
def nubedepolvo(h,w): # ruido de muchas escalas, para que el polvo se vaya a jirones y no a lunares
    if not _NP:
        r=np.random.default_rng(1010); o=np.zeros((h,w),f32)
        for c in (3,6,12,24,48,96,192): o+=cv2.resize(r.normal(0,1,(c+2,int(c*w/h)+2)).astype(f32),(w,h),interpolation=cv2.INTER_CUBIC)*(3./c)**.85
        _NP['o']=(o-o.mean())/o.std()
    return _NP['o']
@plano
def H10f(t,D): # el agua limpia el polvo; con luz rasante quedan cinco letras
    a,j,fr,g,g2=piz(); k=suave(t/D,.1); z=mz(.86,1.02,k); M=cv2.getRotationMatrix2D((1165,640),math.degrees(mz(-.03,.02,k)),z); M[:,2]+=(W/2-1165,H/2-640); w=lambda x:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    A,J,FR,g_,g2_=[w(x) for x in (a,j,fr,g,g2)]; ma=w(nubedepolvo(a.shape[0],a.shape[1])); lim=sm(-.18,.18,ease((t-.8)/2.6)*1.5-.1-(XX/W*.7+.3*YY/H+ma*.085)); pol=np.clip(.60+.10*ma+.10*(g2_-.5),.2,.86)*(1-lim*.95) # polvo: una película mate, no grumos
    alb=A*1.25+FR[...,None]*.16*lim[...,None]; alb=alb*(1-pol[...,None])+np.array([.34,.295,.235],f32)*(.75+.5*g2_)[...,None]*pol[...,None]; e=sm(3.0,5.6,t); al=alb+J[...,None]*np.array([.58,.59,.56],f32)*(lim*(.10+.72*e))[...,None]
    h=(g2_*.55+cv2.GaussianBlur(g_,(0,0),3)*1.5+cv2.GaussianBlur(J,(0,0),1.6)*.45*lim); x=mz(260,620,ease(t/6.2)); im=textura(al,h,x,-160+60*k,mz(230,420,e),(1.12,.95,.74),.13,esp=.10*float(lim.mean()),r=.95,f=4.6); wet=lim*(1-lim)*4; im=im+(wet*.045)[...,None]*np.array([.7,.85,1.],f32)
    # marco de madera
    return rec(fin(np.clip(im,0,None)**.92,.95),t)
@plano
def H10g(t,D): # la pizarra junto a la cruz del mapa
    k=suave(t/D,.12); return M3('h10g',dict(cal=1.05*fuerza(t*.4),frio=.9),k,dict(cx=.655,cy=.45,z=1.50,px=-.10,py=0,pz=.2,rol=.012),dict(cx=.555,cy=.38,z=1.28,px=.08,py=0,pz=.0,rol=-.008))
vuelo('h10h',[(0,31900,11700,45,30650,13350,70),(1,32700,10700,170,30500,13600,110)],44,(290,6),dict(noche=.22,luz=1.35,amb=.52,cb=(.34,.30,.31),nubes=.9,bruma=1/14000,olas=.8))
@plano
def H10h(t,D): # leña verde y una columna de humo propia; nadie contesta
    k=suave(t/D,.1); im,d,c=aire('h10h',k,t,prof=True,gr=dict(sat=.55,exp=1.35)); x,y,z=pantalla(c,(30900,13230,14)); e=1500/z; h=ease(t/3.4)*560*e+30; im=columna(im,x,y+3,t*30,e=1.15*e,ang=72,op=.96,luz=(.74,.70,.68),som=(.33,.32,.33),sube=.25+.75*ease(t/3.4)); im=punto(im,c,None,(30900,13230,14),7,(1.,.42,.12),1.2+.2*math.sin(t*11),3.); return rec(fin(chispas(im,t,16,(x/W,y/H),.03,6,fz=.35,alto=.12),.9),t)
