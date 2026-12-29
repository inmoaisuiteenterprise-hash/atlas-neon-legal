# dun10.py: la brasa, la travesía por el monte y el depósito (bloques 9 y 10)
from dunlib import *; from dun8 import niebla_ladera
OCT=dict(luz=1.9,nubes=.8,olas=1.8,bruma=1/16000,sc=(328,12,.8))
vuelo('v9c',[(0,13780,18250,alt(13780,18250)+28,17000,17500,120),(1,13830,18240,alt(13830,18240)+30,17000,17520,140)],34,(64,9),dict(luz=1.6,nubes=.9,olas=1.6,bruma=1/16000,sc=(64,9,.9)),dict(exp=1.1))
vuelo('v9e',[(0,17560,17900,130,17760,17560,0),(1,17500,17760,95,17780,17540,0)],30,(300,7),dict(luz=1.1,amb=.7,nubes=.9,olas=2.0,noche=.42,bruma=1/9000,sc=(300,7,.9)),dict(exp=1.25))
vuelo('v9f',[(0,20480,19420,9,21300,18650,130),(1,20520,19380,7,21300,18630,130)],36,(300,14),dict(luz=1.7,nubes=.9,olas=2.4,bruma=1/9000,sc=(300,14,.9)),dict(exp=1.1))
vuelo('v9j',[(0,21450,18330,alt(21450,18330)+40,13700,18200,200),(1,21420,18320,alt(21420,18320)+40,13700,18200,240)],24,(300,16),dict(luz=1.9,nubes=.7,olas=1.5,bruma=1/16000,sc=(300,16,.7)),dict(exp=1.1))
tres=lambda t,D,a,b,A,B,C,f=.6: dos(t,D,a,A,lambda u,T:dos(u,T,(b-a)/(1-a),B,C,f),f)
@plano
def D09a(t,D):
    def A(t,T): k=t/T; return fin(cli('irene2',t,.5,sat=.35,con=1.2,exp=.9,z=1.72+.10*k,cx=.33+.02*k,cy=.36),.75)
    def B(t,T): return M('armazon2',dict(sol=mz(4.2,3.4,t/T),cielo=3.3),suave(t/T,.1),dict(cx=.66,cy=.48,z=1.95,px=.10,py=.03,pz=.2),dict(cx=.56,cy=.50,z=1.35,px=-.08,py=-.01,pz=.0))
    def C(t,T): return M('lisa',dict(luz=1.7,cielo=1.5),suave(t/T,.1),dict(cx=.40,cy=.42,z=1.55,px=-.07,py=.02,pz=.1),dict(cx=.50,cy=.45,z=1.12,px=.07,py=0,pz=0))
    return tres(t,D,.43,.74,A,B,C)
@plano
def D09b(t,D): im,o=F_('chozas',[(0,.42,.52,1.25,.10,.02,.0),(1,.55,.58,1.75,-.08,.0,.2)],suave(t/D,.1)); return im
NOM=[('KNUDSEN', 0.325, 0.555), ('WALTERS', 0.675, 0.555), ('GRATTAN', 0.325, 0.665), ('EYRE', 0.675, 0.665)]
@functools.lru_cache(5)
def _nom(n): # nombres cosidos en la lona del bote, uno a uno
    import dun6; a=dun6.cosido(0); h,w=a.shape[:2]; m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); f=ft('/tmp/out/f/kodemono_KodeMono.ttf' if os.path.exists('/tmp/out/f/kodemono_KodeMono.ttf') else ND_,int(h*.092))
    for s,x,y in NOM[:n]: d.text((w*x,h*y),s,255,f,'mm',stroke_width=2,stroke_fill=255)
    m=np.asarray(m,f32)/255; so=np.roll(cv2.GaussianBlur(m,(0,0),4),(5,4),(0,1))*.5; m=cv2.GaussianBlur(m,(0,0),.9)*(.78+.22*np.sin(np.add.outer(np.arange(h)*.9,np.arange(w)*.55))); return np.ascontiguousarray(((a*(1-so[...,None]))*(1-m[...,None])+np.array([.86,.82,.72],f32)*(.75+.25*a.mean(2,keepdims=True)/max(.05,float(a.mean())))*m[...,None]).astype(f32))
@plano
def D09c(t,D):
    def A(t,T):
        T_=[.36*T+i*.13*T for i in range(4)]; n=sum(t>=q for q in T_); k=suave(t/T,.1); g=lambda n:mesa3('cose',{},cx=mz(.49,.51,k),cy=mz(.60,.66,k),z=mz(1.10,1.24,k),px=mz(-.07,.07,k),py=0,pz=.05,img=_nom(n)).im
        im=g(n); 
        if n and t-T_[n-1]<.35: q=ease((t-T_[n-1])/.35); im=g(n-1)*(1-q)+im*q
        return fin(im,.85)
    def B(t,T): return M('cer_cd',dict(luz=3.2,cielo=2.8),suave(t/T,.1),dict(cx=.50,cy=.55,z=1.2,px=-.07,py=.02,pz=0),dict(cx=.52,cy=.50,z=1.5,px=.07,py=0,pz=.25))
    return dos(t,D,.64,A,B,.5)
def bra(t,k,A,B,fu=1.7,fr=1.4,vi=1.,n='brasa_n'): return M(n,dict(fuego=fu*(1+vi*(.10*math.sin(t*6.1)+.07*math.sin(t*10.3+1))),frio=fr),suave(k,.1),A,B)
@plano
def D09d(t,D):
    def A(t,T): return bra(t,t/T,dict(cx=.42,cy=.42,z=1.75,px=-.10,py=.02,pz=.0),dict(cx=.50,cy=.50,z=1.12,px=.08,py=0,pz=.1),mz(.25,1.7,ease(sm(.25,.95,t/T))),1.9,.6)
    def B(t,T): return bra(t+6,t/T,dict(cx=.52,cy=.52,z=1.6,px=-.07,py=.02,pz=.1),dict(cx=.50,cy=.50,z=2.3,px=.07,py=0,pz=.35))
    return dos(t,D,.66,A,B,.6)
@plano
def D09e(t,D):
    def A(t,T):
        k=suave(t/T,.1); im,d,c=mar('v9e',k,t); x,y=17735+1.6*t,17610-1.0*t; im=lona_en(im,d,c,x,y,t,'a',ritmo=.42,exp=.8,bru=.06); u,v,w=donde_(c,x,y,.9); e=c[12]/w; fl=1+.12*math.sin(t*8)+.08*math.sin(t*13); r2=(XX-u)**2+((YY-v)*1.3)**2; g=(np.exp(-r2/(1.0*e)**2)*1.1+np.exp(-r2/(7*e)**2)*.30)[...,None]*fl; return fin(im+g*np.array([1.,.42,.12],f32),.7)
    def B(t,T): return bra(t+11,t/T,dict(cx=.55,cy=.50,z=2.5,px=.08,py=.02,pz=.35),dict(cx=.47,cy=.50,z=1.75,px=-.07,py=0,pz=.1),mz(1.2,1.9,t/T),.9)
    return dos(t,D,.52,A,B,.6)
@plano
def D09f(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v9f',k,t); x,y=20526+1.2*t,19352-1.2*t; return fin(lluvia(lona_en(im,d,c,x,y,t*1.25,'v',ritmo=.5,exp=.8,bru=.05),t,.10,.3),.7)
    def B(t,T): k=t/T; return fin(cli('irene2',t,6.5,sat=.32,con=1.25,exp=.85,z=2.35+.12*k,cx=.40,cy=.50),.8)
    return dos(t,D,.58,A,B,.45)
def giraim(im,a,z,dx,dy): M_=cv2.getRotationMatrix2D((W/2,H/2),a,z); M_[:,2]+=(dx,dy); return cv2.warpAffine(im.astype(f32),M_,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
@plano
def D09g(t,D):
    k=t/D; q=sm(.45,1.,k)**2; im=bra(t+15,k,dict(cx=.50,cy=.50,z=1.9,px=-.06,py=.02,pz=.1),dict(cx=.50,cy=.50,z=2.5,px=.06,py=0,pz=.4),1.8*(1-.55*q),1.0); im=giraim(im,-34*q,1+.55*q,40*q,150*q)
    if q>.02: # el agua entra por un lado y lo cubre
        n=niebla2(t*2.6,3.2,33,14,12); fr=1.25-1.35*sm(.62,1.,k); m=sm(-.06,.07,(XX/W+.34*(n-.5))-fr)[...,None]; es=np.exp(-(((XX/W+.34*(n-.5))-fr)/.05)**2)[...,None]; ag=np.array([.07,.11,.13],f32)*(.6+1.3*n[...,None])+.35*np.clip(n[...,None]-.62,0,1); im=im*(1-m*.93)+ag*m*.93+es*(.15+.5*n[...,None])*.35
    return fin(im,.8)
@functools.lru_cache(1)
def _frias(): # las mismas brasas, ya apagadas y mojadas: sin color de fuego, con luz de día
    f=np.load('/tmp/m/m3/brasa_n_fuego.npy').astype(f32); c=np.load('/tmp/m/m3/brasa_n_frio.npy').astype(f32); g=f@np.array([.5,.35,.15],f32); g=.42*g/(1+g*1.1); m=cv2.GaussianBlur(cv2.dilate((np.maximum(f.max(2),c.max(2)*3)>.9).astype(np.uint8),np.ones((3,3),np.uint8)).astype(f32),(0,0),1.2)[...,None]; h=(g[...,None]*np.array([.86,.96,1.06],f32)+c*2.4).astype(f32); ce=.05+.10*np.clip(h.mean(2,keepdims=True)/2.5,0,1); return h*(1-m)+ce*np.array([.95,1,1.05],f32)*m,f
def fria(t,k,A,B,cal=0.):
    a,f=_frias(); k=suave(k,.1); return mesa3('brasa_n',{},img=capa._aces(np.clip(a+f*cal,0,None),2.1).astype(f32),**{q:mz(A[q],B[q],k) for q in A}).im
@plano
def D09h(t,D):
    k=t/D; im=fria(t,k,dict(cx=.48,cy=.50,z=1.75,px=-.06,py=.02,pz=.1),dict(cx=.52,cy=.50,z=1.35,px=.06,py=0,pz=.0),.9*math.exp(-t*1.9)); return fin(JR.columna(im,W*.5,H*.60,40+t*26,1.9,82,.75*sm(0,.5,t)*(1-.55*k),(.70,.72,.74),(.34,.36,.39)),.8)
@plano
def D09i(t,D):
    def A(t,T): return M('cer_cd',dict(luz=mz(2.6,3.8,t/T),cielo=2.8),suave(t/T,.1),dict(cx=.44,cy=.55,z=1.9,px=-.08,py=.02,pz=.1),dict(cx=.56,cy=.50,z=2.2,px=.08,py=0,pz=.2))
    def B(t,T): return fin(cli('v087_0',t,.2,sat=.6,con=1.1,exp=1.0,z=1.5+.08*t/T,cx=.5,cy=.45),.8)
    return dos(t,D,.60,A,B,.5)
@plano
def D09j(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v9j',k,t,ss=1); X,Y=13780,18230; return fin(humo_en(im,d,c,(X,Y,alt(X,Y)),620,430,40,t+2,.9,(.72,.70,.66),vel=36),.65)
    def B(t,T): return fin(fria(t,t/T,dict(cx=.55,cy=.52,z=1.95,px=.06,py=.02,pz=.1),dict(cx=.48,cy=.50,z=1.45,px=-.06,py=0,pz=.0)),.8)
    return dos(t,D,.66,A,B,.7)
def monte(n,t,k,a,z,cx,cy,sat=.3,exp=1.05): return fin(cli(n,t,a,sat=sat,con=1.2,exp=exp,z=z,cx=cx,cy=cy),.85)
@plano
def D10a(t,D): k=t/D; return monte('hirc0',t,k,.5,1.30+.10*k,.42+.10*k,.46)
@plano
def D10b(t,D): return dos(t,D,.40,lambda t,T:monte('hirc2',t,t/T,.5,1.25+.10*t/T,.60,.42,.28,.95),lambda t,T:M('cruz',dict(haz=1.8,cielo=2.4),suave(t/T,.1),dict(cx=.24,cy=.34,z=2.3,px=-.10,py=.02,pz=.0),dict(cx=.30,cy=.30,z=2.7,px=.10,py=0,pz=.3)),.6)
@plano
def D10c(t,D): return M('rama',dict(haz=mz(1.4,2.4,t/D),cielo=2.0),suave(t/D,.08),dict(cx=.46,cy=.42,z=1.10,px=-.10,py=.02,pz=0),dict(cx=.44,cy=.57,z=2.0,px=.08,py=0,pz=.2))
@plano
def D10d(t,D):
    def A(t,T): return fin(cli('rio0',t,.5,sat=.3,con=1.2,exp=.85,z=1.35+.08*t/T,cx=.62,cy=.55),.8)
    def B(t,T): return M('poste',dict(haz=mz(.15,.9,ease(t/T)),cielo=1.7),suave(t/T,.1),dict(cx=.42,cy=.50,z=1.10,px=-.09,py=.02,pz=0),dict(cx=.50,cy=.44,z=1.75,px=.03,py=0,pz=.15))
    return dos(t,D,.42,A,B,.5)
@plano
def D10e(t,D): return M('poste',dict(haz=mz(.9,1.9,t/D),cielo=1.7),suave(t/D,.2),dict(cx=.50,cy=.44,z=1.75,px=.03,py=0,pz=.15),dict(cx=.505,cy=.43,z=2.45,px=.07,py=0,pz=.25))
@plano
def D10f(t,D):
    def A(t,T): return M('caseta',dict(sol=2.6,relleno=2.8),suave(t/T,.1),dict(cx=.42,cy=.50,z=1.06,px=-.10,py=.02,pz=0),dict(cx=.52,cy=.50,z=1.40,px=.08,py=0,pz=.2))
    def B(t,T): return M('caseta',dict(sol=2.7,relleno=2.8),suave(t/T,.1),dict(cx=.34,cy=.55,z=2.0,px=-.08,py=.02,pz=.2),dict(cx=.68,cy=.55,z=2.0,px=.08,py=0,pz=.2))
    return dos(t,D,.45,A,B,.7)
@plano
def D10g(t,D): return M('cajas',dict(haz=mz(.7,1.8,ease(t/D)),frio=1.3),suave(t/D,.1),dict(cx=.30,cy=.50,z=2.0,px=-.08,py=.0,pz=.2),dict(cx=.52,cy=.50,z=1.10,px=.07,py=0,pz=0))
@plano
def D10h(t,D): return M('pap_aviso',dict(lam=1.3,frio=1.1),suave(t/D,.1),dict(cx=.40,cy=.26,z=1.75,px=-.08,py=.02,pz=.1),dict(cx=.47,cy=.42,z=1.08,px=.08,py=0,pz=.0))
@plano
def D10i(t,D): return M('pap_aviso',dict(lam=mz(1.2,1.4,t/D),frio=mz(1.1,.8,t/D)),suave(t/D,.1),dict(cx=.42,cy=.55,z=1.35,px=.05,py=.02,pz=.0),dict(cx=.44,cy=.62,z=1.75,px=-.05,py=0,pz=.2))
