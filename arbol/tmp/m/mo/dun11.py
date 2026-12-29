# dun11.py: el regreso, el rescate y el cierre (bloques 11 a 13)
from dunlib import *; from dun10 import tres; from dun1 import MAN,CL,b1; import dun8; from dunlib import _ac
vuelo('v11a',[(0,29330,13010,2.6,30300,12960,10),(1,29345,13012,2.2,30300,12960,12)],28,(328,14),dict(luz=2.1,nubes=.6,olas=.8,bruma=1/22000,sc=(328,14,.6)),dict(exp=1.12))
vuelo('v11c',[(0,20900,8600,420,22600,10100,120),(.55,18700,9500,360,20600,10800,120),(1,17300,11200,330,14000,17800,120)],44,(300,22),dict(luz=2.1,nubes=.5,olas=1.5,bruma=1/40000,lejos=90000,sc=(300,22,.5)),dict(exp=1.08))
vuelo('v11d',[(0,13776,18060,alt(13776,18060)+16,13560,16000,20),(1,13772,18050,alt(13772,18050)+16,13560,16000,32)],26,(330,13),MAN,CL)
vuelo('v11g',[(0,13676,17334,2.4,13706,17286,2.6),(1,13670,17330,2.2,13704,17287,2.6)],19,(330,13),{**MAN,'olas':1.5},CL)
vuelo('v11h',[(0,13652,17374,4.2,13716,17276,3.2),(1,13655,17369,3.4,13714,17280,3.0)],8.5,(330,13),MAN,CL)
vuelo('v12a',[(0,29330,13010,5,30300,12700,120),(1,29345,13012,5,30300,12700,140)],30,(328,18),dict(luz=2.2,nubes=.6,olas=.8,bruma=1/22000,sc=(328,18,.6)),dict(exp=1.12))
vuelo('v13f',[(0,13776,18010,alt(13776,18010)+7,13800,15000,20),(1,13776,18004,alt(13776,18004)+7,13900,15000,24)],15,(328,7),dict(luz=1.7,nubes=.7,olas=1.3,bruma=1/16000,sc=(328,7,.7)),dict(exp=1.1))
@plano
def D11a(t,D):
    def A(t,T): return M('caseta',dict(sol=2.6,relleno=2.8),suave(t/T,.1),dict(cx=.60,cy=.45,z=1.9,px=.08,py=.02,pz=.2),dict(cx=.50,cy=.50,z=1.25,px=-.06,py=0,pz=0))
    def B(t,T): k=suave(t/T,.1); im,d,c=mar('v11a',k,t); return fin(bote_en(im,d,c,29378+.9*t,13006-.2*t,t,'lado',exp=1.15,s=1.),.7)
    return dos(t,D,.46,A,B,.5)
@plano
def D11b(t,D): im,o=F_('super',[(0,.36,.40,2.5,-.10,.02,.0),(.55,.55,.36,2.3,.0,0,.1),(1,.68,.38,2.6,.10,-.01,.25)],suave(t/D,.1),con=1.08,exp=1.02); return im
@plano
def D11c(t,D): return fin(aire('v11c',suave(t/D,.08),t,ss=1),.65)
@plano
def D11d(t,D): return fin(aves(aire('v11d',suave(t/D,.1),t),t,6,9,.6,.3,.6,.8,.015),.7)
@plano
def D11e(t,D): k=suave(t/D,.1); T=t+3; im,d,c=mar('v1a',k,T); x,y=b1(T); return fin(aves(bote_en(im,d,c,x,y,T,'proa',exp=1.3,bru=.04),T,7,5,.25,.22,.6,.8,.015),.7)
@functools.lru_cache(2)
def _loma(sem=3): # perfil de la orilla en primer término: roca y matas a contraluz (máscara grande, se mueve con la cámara)
    w,h=2600,700; r=np.random.default_rng(sem); x=np.arange(w); y=330+70*np.sin(x/520+.6)+26*np.sin(x/171+2)+cv2.GaussianBlur(r.normal(0,1,(1,w)).astype(f32),(0,0),22)[0]*70+cv2.GaussianBlur(r.normal(0,1,(1,w)).astype(f32),(0,0),4)[0]*7; m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(np.r_[np.stack([x,y],1),[(w,h),(0,h)]]*8)],255,cv2.LINE_AA,3)
    for _ in range(420): # briznas de hierba en matas
        c_=r.integers(0,w) if _%7==0 else c_; a=c_+r.normal(0,16); a=int(np.clip(a,0,w-1)); l=r.uniform(14,46); g=r.normal(0,.5); p=np.array([(a,y[a]+4),(a+g*l*.4,y[a]-l*.6),(a+g*l,y[a]-l)]); cv2.polylines(m,[np.int32(p*8)],False,255,2,cv2.LINE_AA,3)
    return m.astype(f32)/255,y
def orilla(im,k,t,alto=118,x0=150,y0=1000,sep=.0,mv=60): # once siluetas de espaldas, mirando al mar
    from gente import silueta; m,y=_loma(); dx=-120-mv*k; dy=y0-330-14*k; e=1.04; M_=np.float32([[e,0,dx],[0,e,dy]]); g=cv2.warpAffine(m,M_,(W,H),borderMode=cv2.BORDER_REPLICATE); q=alto/600.; f=np.zeros((H,W),f32); X0=x0-mv*k; r=np.random.default_rng(12); u=0.
    for i in range(11): # cada uno apoya los pies en el terreno; se mueven apenas, cada cual a su ritmo
        u+=(r.uniform(.30,.62) if i%4 else r.uniform(.72,.98))*alto; xc=X0+u-.5*alto; gx=int(np.clip((xc-dx)/e,0,2599)); base=y[gx]*e+dy+9; esc=q*r.uniform(.93,1.05); u+=(.62*alto if (i*4)%11==8 else 0); sh=.010*math.sin(t*.8+i*1.9); a=silueta((i*4)%11); a=a[:,::-1].copy() if (i*4)%11==8 else a; a=cv2.GaussianBlur(a,(0,0),.42/esc) if esc<.7 else a; f=np.maximum(f,cv2.warpAffine(a,np.float32([[esc,-sh,xc-esc*350+sh*730],[0,esc,base-esc*730]]),(W,H),flags=cv2.INTER_LINEAR))
    o=np.maximum(g,f); o=cv2.GaussianBlur(o,(0,0),1.1)[...,None]; ti=np.array([.035,.040,.045],f32)+.03*np.clip((YY-y0)/200,0,1)[...,None]; bo=np.clip(cv2.GaussianBlur(o[...,0],(0,0),2)-np.roll(cv2.GaussianBlur(o[...,0],(0,0),2),(3,-2),(0,1)),0,1)[...,None]*.22*np.array([1,.95,.85],f32); return im*(1-o)+(ti+bo)*o
@plano
def D11f(t,D): k=suave(t/D,.1); T=t+9.5; im,d,c=mar('v1a',k,T); x,y=b1(T-7); return fin(orilla(bote_en(im,d,c,x+2.0+.5*t,y-2.2*t,T,'proa',exp=1.3,bru=.04),k,t,128,120,905)*1.22,.6)
def giraim_(im,a,z): M_=cv2.getRotationMatrix2D((W/2,H/2),a,z); return cv2.warpAffine(im.astype(f32),M_,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
@plano
def D11g(t,D):
    def A(t,T): k=suave(t/T,.1); q=t+40; im,d,c=mar('v11g',k,q); return fin(bote_en(im,d,c,13699+.5*t,17292-.3*t,q*1.2,'lado',exp=1.15,s=1.),.7)
    def B(t,T): k=suave(t/T,.1); q=t+13; im,d,c=mar('v1b',k,q); x,y=b1(t+5); return fin(orilla(bote_en(im,d,c,x+8.0+.9*t,y-7-1.5*t,q,'proa',exp=.9,bru=.03),k,t+5,168,60,915)*1.2,.6)
    return dos(t,D,.52,A,B,.5)
@plano
def D11h(t,D): k=suave(t/D,.1); q=t+52; im,d,c=mar('v11h',k,q); return fin(bote_en(im,d,c,13712-1.0*t,17281+1.6*t,q,'proa',exp=1.0,bru=.02),.7)
@plano
def D11i(t,D): im,o=F_('grupo',[(0,.40,.55,2.6,-.10,.02,.3),(.35,.46,.52,1.9,-.03,0,.15),(1,.50,.47,1.08,.08,-.02,.0)],suave(t/D,.1),con=1.1,exp=1.0); return im
@functools.lru_cache(1)
def _band():
    w,h=2200,900; r=np.random.default_rng(7); a=np.full((h,w,3),(.80,.765,.66),f32); n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(f32),(0,0),40); a*=(1+.05*n/n.std())[...,None]; te=(.5+.5*np.sin(np.arange(w)*1.05))[None]*.05+(.5+.5*np.sin(np.arange(h)*1.05))[:,None]*.05; a*=(.95+te)[...,None]
    m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); f=ft(ND_,290); x=190; s='BIENVENIDOS'; ws=[f.getlength(c) for c in s]; e=(w-300-sum(ws))/10; x=170
    for i,(c_,q) in enumerate(zip(s,ws)): d.text((x,h*.52+10*math.sin(i*2.1)),c_,255,f,'lm',stroke_width=5,stroke_fill=255); x+=q+e
    m=np.asarray(m,f32)/255; bo=np.roll(m,(6,8),(0,1))-m; a*=(1-.35*cv2.GaussianBlur(np.maximum(bo,0),(0,0),4))[...,None]; a=a*(1-m[...,None])+np.array([.50,.105,.075],f32)*(1+.5*te[...,None])*m[...,None]
    for y in (28,h-28):
        for x in range(30,w-30,34): cv2.line(a,(x,y-7),(x+15,y+7),(.45,.40,.30),4,cv2.LINE_AA)
    for x in (30,w-26):
        for y in range(40,h-30,34): cv2.line(a,(x-6,y),(x+6,y+15),(.45,.40,.30),4,cv2.LINE_AA)
    al=np.ones((h,w),f32); al[:, -8:]=0; return a,al
def bandera(im,t,x0,y0,an,ang=0.): # tela atada a un mástil a la izquierda: ondas que corren hacia el borde libre
    a,al=_band(); h,w=a.shape[:2]; e=an/w; X=(XX-x0)/e; Y=(YY-y0)/e; u=np.clip(X/w,0,1.1); am=70*u**.8; f=lambda u:am*(.75*np.sin(u*8.2-t*5.1+Y/h*1.2)+.42*np.sin(u*14.1-t*7.7-Y/h*1.9)+.22*np.sin(u*23-t*11.3+Y/h*3)); z=f(u); zx=(f(u+.004)-z)/(.004*w); caida=55*u**2; sx=X+.35*z*0+18*np.sin(u*9-t*5)*u; sy=Y-z*.62-caida
    o=cv2.remap(a,sx.astype(f32),sy.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); m=cv2.remap(al,sx.astype(f32),sy.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); m=cv2.GaussianBlur(m,(0,0),.8); lu=np.clip(.80-1.15*zx,.32,1.25)[...,None]; o=o*lu*np.array([1.02,1.0,.97],f32)*.95
    px=x0-14; pm=np.clip(9-np.abs(XX-px-(YY-H/2)*.004)+.5,0,1)*np.clip((YY-(y0-90))/2,0,1); pc=np.clip(.62-.5*(XX-px)/9,.15,1)[...,None]*np.array([.40,.34,.27],f32)*(.85+.15*np.sin(YY/7+np.sin(YY/53)*4))[...,None]; im=im*(1-pm[...,None])+pc*pm[...,None]; return im*(1-m[...,None])+o*m[...,None]
@plano
def D12a(t,D):
    k=suave(t/D,.1); im,d,c=mar('v12a',k,t,ss=1); im=cv2.GaussianBlur(im.astype(f32),(0,0),2.2); return fin(bandera(im,t+3,mz(250,215,k),mz(235,215,k),mz(1430,1530,k)),.6)
@plano
def D12b(t,D): im,o=F_('campa',[(0,.74,.30,3.0,.10,.0,.3),(.35,.70,.34,2.6,.04,0,.2),(1,.50,.50,1.08,-.08,.02,.0)],suave(t/D,.1),con=1.12,exp=1.02); return im
@plano
def D12c(t,D): return M('muelle',dict(luz=2.8,frio=2.6),suave(t/D,.08),dict(cx=.22,cy=.44,z=2.6,px=-.12,py=.02,pz=.3),dict(cx=.55,cy=.50,z=1.12,px=.10,py=0,pz=0))
@plano
def D12d(t,D):
    def A(t,T): return fin(cli('v087_1',t,.0,sat=.9,con=1.05,exp=1.0,z=1.55+.06*t/T,cx=.44,cy=.30),.7)
    def B(t,T): im,o=F_('super',[(0,.50,.50,1.10,-.08,.0,.0),(1,.52,.42,1.55,.08,0,.2)],suave(t/T,.1),con=1.08,exp=1.02); return im
    return dos(t,D,.40,A,B,.5)
@functools.lru_cache(1)
def _mesa():
    import madera; a=madera.tabla(3600,1500,11)[0]; a=np.asarray(a,f32); a=a/255 if a.max()>2 else a; a=cv2.resize(a[...,:3],(4200,2600)); return (a*np.array([.62,.55,.50],f32)).astype(f32)
def _pon(b,a,cx,cy,e,g,alt_=1.):
    h,w=a.shape[:2]; M_=np.float32([[e*math.cos(g),-e*math.sin(g),0],[e*math.sin(g),e*math.cos(g),0]]); M_[:,2]=np.array([cx,cy])-M_[:,:2]@np.array([w/2,h/2]); hh,ww=b.shape[:2]; o=cv2.warpAffine(a,M_,(ww,hh),flags=cv2.INTER_AREA); m=cv2.warpAffine(np.ones((h,w),f32),M_,(ww,hh)); s=cv2.warpAffine(m,np.float32([[1,0,22*alt_],[0,1,34*alt_]]),(ww,hh)); s=up2(cv2.GaussianBlur(cv2.resize(s,(ww//4,hh//4)),(0,0),2+5*alt_),ww,hh); b=b*(1-.62*s*(1-m))[...,None]; return b*(1-m[...,None])+o*m[...,None]
def up2(a,w,h): return cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR)
@functools.lru_cache(1)
def _cert():
    b=_mesa().copy(); c=cv2.imread('/tmp/m/dun/certificado.png')[...,::-1].astype(f32)/255
    for x,y,g in ((900,1420,.10),(3350,1350,-.13),(1650,1240,-.05),(2620,1330,.06)): b=_pon(b,c,x,y,.95,g,.5)
    return b
@functools.lru_cache(1)
def _tele(): return _pon(_cert().copy(),cv2.imread('/tmp/m/dun/telegrama.png')[...,::-1].astype(f32)/255,2150,1330,1.05,-.03,.8)
def tablero(a,K,k): return carta(K,k,(np.clip(a,0,1)*255).astype(np.uint8),.46,.42,.40,.72)
@plano
def D12e(t,D):
    def A(t,T): return fin(tablero(_cert(),[(0,1500,1150,1500,.42,.05),(1,2500,1300,1750,.52,-.04)],suave(t/T,.1)),.85)
    def B(t,T):
        q=np.clip(t/.55,0,1); K=[(0,2150,1330,2250,.50,-.05),(1,2080,1360,1500,.42,.04)]
        if q<1: b=_pon(_cert().copy(),cv2.imread('/tmp/m/dun/telegrama.png')[...,::-1].astype(f32)/255,2150,1330-1500*(1-q)**2,1.05+.25*(1-q)**2,-.03+.35*(1-q)**2,.8+2.5*(1-q)); return fin(tablero(b,K,suave(t/T,.1)),.85)
        return fin(tablero(_tele(),K,suave(t/T,.1)),.85)
    return dos(t,D,.50,A,B,.3)
@plano
def D13a(t,D):
    def A(t,T): im,o=F_('isla',[(0,.50,.52,1.05,-.06,.0,.0),(1,.52,.50,1.35,.06,0,.2)],suave(t/T,.1),con=1.1); return im
    def B(t,T): im,o=F_('bote',[(0,.70,.45,1.55,.10,.02,.0),(1,.60,.60,1.75,-.05,0,.2)],suave(t/T,.1)); return im
    return dos(t,D,.52,A,B,.6)
@plano
def D13b(t,D): im,o=F_('bote',[(0,.30,.60,2.3,-.10,.02,.2),(.5,.66,.62,2.3,.06,0,.2),(1,.52,.72,2.0,.0,-.02,.3)],suave(t/D,.1)); return im
@plano
def D13c(t,D): return M('armazon2',dict(sol=mz(3.6,4.8,t/D),cielo=3.0),suave(t/D,.1),dict(cx=.44,cy=.52,z=1.30,px=-.10,py=.02,pz=.0),dict(cx=.54,cy=.50,z=1.55,px=.08,py=0,pz=.15))
@plano
def D13d(t,D): return M('cruz',dict(haz=mz(1.6,2.2,t/D),cielo=2.0),suave(t/D,.1),dict(cx=.44,cy=.52,z=1.70,px=-.10,py=.02,pz=.1),dict(cx=.51,cy=.50,z=1.15,px=.08,py=0,pz=0))
@plano
def D13e(t,D): return M('pap_lib',dict(lam=1.35,frio=1.2),suave(t/D,.1),dict(cx=.40,cy=.36,z=1.85,px=-.08,py=.02,pz=.1),dict(cx=.52,cy=.56,z=1.35,px=.08,py=0,pz=.0))
@plano
def D13f(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v13f',k,t,ss=1); return fin(dun8.barco(im,d,c,13800+12*t,15750-14*t,102,t,exp=.62,bru=.10,col=(.66,.60,.52)),.6)
    def B(t,T): return fin(dun8.cubierta(t*.8,T,3.),.7)
    return dos(t,D,.38,A,B,.8)
@functools.lru_cache(1)
def _tx_hielo():
    r=np.random.default_rng(6); a=np.zeros((1024,1024),f32)
    for s,p in ((90,.35),(30,.30),(9,.30),(2.5,.26)): q=np.fft.rfft2(r.normal(0,1,(1024,1024))); fy,fx=np.meshgrid(np.fft.fftfreq(1024),np.fft.rfftfreq(1024),indexing='ij'); n=np.fft.irfft2(q*np.exp(-2*(np.pi*s)**2*(fx**2+.2*fy**2))).astype(f32); a+=p*n/n.std()
    return a
def hielo(t,T): # una galería abovedada dentro del hielo, con sus lámparas: la cámara avanza
    k=t/T; z0=6*t+4*ease(k); fo=.86*W; cx=.10*math.sin(t*.5); cy=1.75+.05*math.sin(t*.8); X=(hX-W/2-26*math.sin(t*.4))/fo; Y=-(hY-H*.53)/fo; R=3.0; A=X*X+Y*Y+1e-9
    # paredes: medio cilindro de radio R con eje a 1,6 m del suelo; por debajo, muros rectos
    y0=cy-1.6; b=cx*X+y0*Y; di=np.sqrt(np.maximum(b*b-A*(cx*cx+y0*y0-R*R),0)); s=(-b+di)/A; yy=y0+s*Y; mu=np.where(X>0,(R-cx)/np.maximum(X,1e-6),(-R-cx)/np.minimum(X,-1e-6)); s=np.where(yy<0,mu,s); su=np.where(Y<0,-cy/np.minimum(Y,-1e-6),1e9); pi=su<s; s=np.minimum(s,su); s=np.minimum(s,400.); px,py,pz=cx+s*X,cy+s*Y,z0+s
    an=np.where(py>1.6,np.arctan2(py-1.6,px)*R,np.where(px>0,py-1.6,math.pi*R+1.6-py)); tx=_tx_hielo(); q=lambda u,v,e:cv2.remap(tx,np.mod(u*e,1024).astype(f32),np.mod(v*e,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n=np.where(pi,q(px+9,pz,62),q(pz,an,58)); n2=np.where(pi,q(px+3,pz,210),q(pz,an,190)); fi=1/(1+(s/16)**2); n=n*fi+.25*n*(1-fi); n2=n2*np.clip(1.3-s/9,0,1)
    L=np.zeros_like(s); LL=9.; i0=int(z0/LL); G=np.zeros_like(s)
    for i in range(i0,i0+16):
        zl=i*LL+5; dz=pz-zl; r2=dz*dz+(px)**2+(py-4.2)**2; L+=1/(.55+r2*.26); w=zl-z0
        if w>.6: u=(-cx)/w*fo+W/2+26*math.sin(t*.4); v=H*.53-(4.25-cy)/w*fo; rr=(hX-u)**2+(hY-v)**2; e=.10/w*fo; G+=1.5*np.exp(-rr/(e*e+1.5))+.32*np.exp(-np.sqrt(rr)/(e*5+3))*min(1,w/3)
    ve=np.where(pi,.62,1.)*(1+.24*n+.20*n2); ar=1-.16*np.exp(-((np.mod(pz,3.)-1.5)/.10)**2)*(~pi); fo_=np.exp(-s/70); co=np.stack([L*.62,L*.60,L*.52],-1)*np.array([1.05,.92,.80],f32)+np.array([.030,.058,.085],f32); im=co*np.array([.80,1.0,1.20],f32)*(ve*ar)[...,None]; im=im*fo_[...,None]+np.array([.30,.33,.34],f32)*(1-fo_[...,None]); im=im+G[...,None]*np.array([1.,.82,.55],f32); return fin(_ac(up(im.astype(f32))*.85,1.9),.85)
@plano
def D13g(t,D):
    from dun5 import corte; T=[4.0,9.0,12.4,17.6,D]; f=.6
    def s(i,u):
        if i==0: k=suave(u/4.6,.1); return fin(corte(k,[(0,.50,.60,2.4),(1,.50,.62,3.0)],u,1.2,1.1).im,.8)
        if i==1: return hielo(u,5.6)
        if i==2: return M('fins',dict(lam=1.25,frio=1.1),suave(u/4.0,.1),dict(cx=.44,cy=.52,z=1.50,px=-.07,py=.02,pz=.1),dict(cx=.48,cy=.50,z=1.15,px=.06,py=0,pz=.0))
        if i==3:
            x=13*ease(np.clip((u-.8)/3.4,0,1)); a=int(x); b=min(13,a+1); g=x-a; k=suave(u/5.8,.1); E=dict(cx=mz(.50,.50,k),cy=mz(.46,.54,k),z=mz(1.10,1.42,k),px=mz(.05,-.05,k),py=0,pz=0); h=lambda n:mesa3('caj%02d'%n if os.path.exists('/tmp/m/m3/caj%02d_lam.npy'%n) else 'caj',dict(lam=1.25,frio=1.1),**E).im
            im=h(a); return fin(entre(im,h(b),g) if g>.02 and b!=a else im,.85)
        q=ease(np.clip(u/3.,0,1)); k=suave(u/(D-17.6),.1); fl=1+.05*math.sin(u*2.1)+.03*math.sin(u*3.7+1); return M('sig',dict(lam=mz(1.0,.8,k),frio=1.1,dentro=(.3+1.3*q)*fl),k,dict(cx=.46,cy=.50,z=1.10,px=-.07,py=.02,pz=0),dict(cx=.52,cy=.50,z=1.45,px=.07,py=0,pz=.15))
    i=sum(t>=x for x in T[:-1]); a=0 if i==0 else T[i-1]; im=s(i,t-a+(f/2 if i else 0)); r=T[i]-t
    if i<4 and r<f/2: q=.5-.5*(2*r/f); q=ease(q); im=im*(1-q)+s(i+1,f/2-r)*q
    elif i>0 and t-a<f/2: q=ease(.5+.5*(t-a)/(f/2)); im=s(i-1,t-(0 if i==1 else T[i-2])+(f/2 if i>1 else 0))*(1-q)+im*q
    return im*sm(D,D-1.4,t)
