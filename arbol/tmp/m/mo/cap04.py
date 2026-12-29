from util import *; import mesa as ME
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
@plano
def H04a(t,D): # musgo, lluvia y ramas: dos planos cortos
    if t<D*.5: k=t/(D*.5); o=gr('f047',[(0,.5,.34,1.05,.06,0,0),(1,.5,.42,1.12,-.05,0,.25)],k); im=noche(o.im,(.72,.86,.82),.70,1.3)*luz(o,.55,.4,.6,.4,.9)
    else: k=(t-D*.5)/(D*.5); o=gr('f052',[(0,.40,.52,1.25,-.06,0,0),(1,.46,.50,1.38,.07,0,.2)],k); im=foto(o,.85,1.2,.60)
    return fin(lluvia(im,t,.36,.12))
@plano
def H04b(t,D): # carrera por la maleza que frena en seco
    v=4.35; L=[('f041',(.38,.50),(.52,.52)),('f038',(.55,.60),(.46,.42)),('f042',(.70,.55),(.52,.60)),('c019',(.42,.40),(.55,.52))]
    if t<v: i=min(2,int(t/v*3)); u=t/v*3-i; n,a,b=L[i]; z=1.15+.75*u*u+.25*u
    else: n,a,b=L[3]; u=1-math.exp(-(t-v)*3.2); i=3; z=1.05+.12*u+.02*(t-v)
    s=(1 if t<v else math.exp(-(t-v)*4)); f=t*2*math.pi*2.7; px=.10*math.sin(f/2)*s; o=vista(carga(n),mz(a[0],b[0],u),mz(a[1],b[1],u)+.012*abs(math.sin(f/2))*s,z,px,.03*math.sin(f)*s,.9*u if i<3 else .35*u,rol=.035*math.sin(f/2+.4)*s); im=(grabado(o,(.50,.62,.60),(.90,.82,.64)) if n[0]=='c' else noche(o.im,(.74,.88,.80),.82,1.3))*luz(o,.5,.45,.62,.32,1.)
    if i<3: # barrido radial del movimiento
        q=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA); a_=q.copy()
        for j in range(1,5): M=cv2.getRotationMatrix2D((W/4,H/4),0,1+.016*j*(.5+u)); a_+=cv2.warpAffine(q,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
        r=np.clip(np.sqrt(((XX/W-.5)*1.5)**2+((YY/H-.5)*1.3)**2)*1.9-.25,0,1)[...,None]; im=im*(1-r)+cv2.resize(a_/5,(W,H))*r
    return fin(im)
def _barro(): # barro empapado con dos rastros: cada pisada distinta, bordes blandos y agua en las hondas
    if 'b' in _c: return _c['b']
    r=np.random.default_rng(12); S_=(1500,2600); n=lambda s,a,k=0:(lambda q:q/q.std()*a)(cv2.resize(cv2.GaussianBlur(np.random.default_rng(k).normal(0,1,(int(S_[0]/s)+3,int(S_[1]/s)+3)).astype(f32),(0,0),1.1),(S_[1],S_[0]),interpolation=cv2.INTER_CUBIC)); h=n(3,.22,1)+n(8,.55,2)+n(26,1.7,3)+n(90,6,7)+n(300,20,4); hu=np.zeros(S_,f32); ag=np.zeros(S_,f32)
    for _ in range(150): # piedrecillas y restos
        x,y,q=r.uniform(0,S_[1]),r.uniform(0,S_[0]),r.uniform(2.5,8)*(2.2 if r.random()<.06 else 1); m=np.zeros(S_,np.uint8); cv2.ellipse(m,(int(x),int(y)),(int(q*r.uniform(1,1.5)),int(q)),r.uniform(0,180),0,360,255,-1,cv2.LINE_AA); x0,x1,y0,y1=int(max(0,x-40)),int(x+40),int(max(0,y-40)),int(y+40); h[y0:y1,x0:x1]+=cv2.GaussianBlur(m[y0:y1,x0:x1],(0,0),1.6).astype(f32)/255*q*.75
    def pata(x,y,a,e,gr=1.,agua=0.): # el barro cede distinto bajo cada dedo; el borde se desmorona hacia dentro
        N=300; G=2; o=N*G//2; yy,xx=np.mgrid[0:N*G,0:N*G].astype(f32); hon=np.zeros((N*G,N*G),f32); ab=r.uniform(.88,1.18)
        def el(dx,dy,rx,ry,g,p,bl): q=np.zeros((N*G,N*G),np.uint8); cv2.ellipse(q,(int(o+dx*ab*G),int(o+dy*G)),(int(rx*gr*G),int(ry*G)),g,0,360,255,-1,cv2.LINE_AA); hon[:]=np.maximum(hon,cv2.GaussianBlur(q,(0,0),bl*G).astype(f32)/255*p)
        pr=r.uniform(-.25,.25); d=lambda s:r.uniform(.72,1.)*(1+pr*s)
        el(0,15,20,14,0,d(0),4.6); el(-13,24,12,11,20,d(-.6),4.6); el(13,24,12,11,-20,d(.6),4.6)
        for dx,dy,rx,ry,g,s in ((-33,-11,9.5,14,-24,-1),(-12,-32,10,15.5,-7,-.4),(13,-32,10,15.5,7,.4),(34,-11,9.5,14,24,1)): el(dx+r.uniform(-2,2),dy+r.uniform(-3,3),rx,ry,g+r.uniform(-6,6),d(s),3.8)
        for dx,dy,g in ((-41,-31,-24),(-15,-54,-6),(16,-54,6),(42,-31,24)):
            if r.random()<.72: el(dx,dy,1.7,4.2,g,r.uniform(.25,.5),1.5)
        w1,w2=[cv2.resize(cv2.GaussianBlur(r.normal(0,1,(16,16)).astype(f32),(0,0),1.),(N*G,N*G),interpolation=cv2.INTER_CUBIC)*9*G for _ in(0,1)]; w3,w4=[cv2.resize(r.normal(0,1,(75,75)).astype(f32),(N*G,N*G),interpolation=cv2.INTER_CUBIC)*.32*G for _ in(0,1)]; hon=cv2.remap(hon,xx+w1+w3,yy+w2+w4,cv2.INTER_LINEAR)
        M=cv2.getRotationMatrix2D((o,o),-math.degrees(a),e/G); M[:,2]+=(x-o,y-o); m=cv2.warpAffine(hon,M,(S_[1],S_[0]),flags=cv2.INTER_AREA); an=cv2.GaussianBlur(m,(0,0),11*e); emp=cv2.warpAffine(m,np.float32([[1,0,-9*e*math.sin(a)],[0,1,9*e*math.cos(a)]]),(S_[1],S_[0])); an=np.clip(.6*an+.7*cv2.GaussianBlur(emp,(0,0),8*e)-m*1.15,0,1)
        fo=r.uniform(.75,1.1); h0=cv2.GaussianBlur(h,(0,0),7); h[:]=h*(1-.7*m)+h0*.7*m-m*20*e*fo+an*17*e*(1+n(14,.25,int(x))); hu[:]=np.maximum(hu,m); ag[:]=np.maximum(ag,sm(1-agua,1.12-agua,m)*(agua>0))
    ag_=(0,.42,0,.30,0,.5)
    for i in range(6): pata(330+i*400+r.uniform(-28,28),1010-i*95+(58 if i%2 else -58)+r.uniform(-16,16),1.33+r.uniform(-.16,.16),1.75*r.uniform(.94,1.05),1.,ag_[i])
    for i in range(8): pata(210+i*292+r.uniform(-22,22),500-i*46+(34 if i%2 else -34)+r.uniform(-12,12),1.43+r.uniform(-.2,.2),1.02*r.uniform(.93,1.06),1.18,(0,0,.38,0,0,.45,0,.3)[i])
    ag=cv2.GaussianBlur(ag,(0,0),3.); h=h*(1-ag)+cv2.GaussianBlur(h,(0,0),30)*ag; al=(.115+n(40,.012,8)+n(5,.007,9))[...,None]*np.array([1.,.80,.60],f32); al=al*(1-.38*hu[...,None])*(1-.55*ag[...,None])+ag[...,None]*np.array([.030,.036,.042],f32); mo=np.clip(np.clip(.42-h/60,0,.75)+ag,0,1); _c['b']=(np.clip(al,.01,1),h,sm(.30,.95,mo)); return _c['b']
@plano
def H04c(t,D): # huellas en el barro (reconstrucción)
    al,h,mo=_barro(); k=suave(t/D,.15); z=mz(.86,1.0,k); x0,y0=mz(120,430,k),mz(330,210,k); M=np.float32([[1/z,0.05,x0],[-.05,1/z,y0+60]]); wp=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); im=textura(wp(al),wp(h)*1.15,mz(2300,1500,k),-460,560,(.86,.95,1.05),amb=.10,esp=.22,f=9.0,r=1.2); return rec(fin(im),t)
def rec(im,*_): return im # 24-12: Ilias no quiere avisos en pantalla; van en la descripción
