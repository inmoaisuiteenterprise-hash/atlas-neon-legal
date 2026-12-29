from util import *; import mesa as ME
from fuego import *
from cap04 import rec
from cap05 import AMB,CASA,punto,pantalla
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
def pag(n,ancho=2400,**k):
    if ('p',n) not in _c: _c['p',n]=ME.foto(cv2.imread(D_+f'tex/pag{n}.jpg'),ancho,**{**dict(mar=320,relieve=.6),**k})
    return _c['p',n]
@plano
def H06a(t,D): # a ras de la página: borrones y letra impresa
    m,cj=pag('073'); q=ruta([(0,2300,2350,math.log(1500),64,-38),(1,1350,1900,math.log(1150),56,-14)]); k=suave(t/D,.12); return fin(ME.pinta(m,q(k),q(min(1,k+1/30/D)),[(mz(2500,900,k),1200,360,1000,1.9)],ambiente=.45,coc_=30),.8)
SB=(.215,.552) # «Sarah's Bosom» en la página 57 del diario
@plano
def H06b(t,D): # el nombre impreso recibe la luz; la tinta de otras páginas se suma
    m,cj=pag('073'); X=320+2400*SB[0]; Y=320+2400*SB[1]; q=ruta([(0,X+420,Y+260,math.log(1750),48,10),(.6,X+150,Y+30,math.log(900),34,2),(1,X+60,Y,math.log(720),28,-2)]); k=suave(t/D,.15); c,cb=q(k),q(min(1,k+1/30/D)); e=sm(1.6,3.6,t); L=[(mz(X+900,X+60,ease(t/3)),Y-230,300,mz(900,330,e),1.9)]; im=ME.pinta(m,c,cb,L,ambiente=.5*(1-.7*e)+.04,coc_=20)
    return fin(im,.9)
@plano
def H06c(t,D): # la orilla del poblado abandonado: hoy hierba, y restos
    A=lambda k:(lambda o:bruma(foto(o,.5,1.2,.84),o,t,.55)*luz(o,.5,.52,.85,.62,.52))(gr('f055',[(0,.44,.52,1.12,.08,0,0),(1,.54,.50,1.26,-.07,0,.25)],k))
    B=lambda k:(lambda o:bruma(foto(o,.5,1.2,.82),o,t,.6)*luz(o,.5,.55,.85,.60,.55))(gr('f045',[(0,.56,.60,1.10,-.06,.02,.0),(1,.46,.54,1.30,.08,-.02,.35)],k))
    a0,a1=2.35,3.45; ka=suave(t/a1,.1); kb=suave(max(0,(t-a0)/(D-a0)),.1) # las dos cámaras siguen andando durante el fundido, sin escalón de luz
    if t<a0: im=A(ka)
    elif t>=a1: im=B(kb)
    else: m=ease((t-a0)/(a1-a0)); im=mezcla(A(ka),B(kb),m)
    return fin(im,.9)
def nombre(im,d,c,pr,a,t,des=0.,txt="SARAH'S BOSOM"): # el nombre como reflejo en el agua
    if ('n',txt) not in _c: _c['n',txt]=letra_mask(txt,300,2600,560)
    M=_c['n',txt]; h,w=M.shape; u,v,Q=_uv_(d,c,pr,w,h); n1=Ru(3,Q[0]*.06+t*6,Q[1]*.10+t*9)-.5; n2=Ru(5,Q[0]*.25+t*20,Q[1]*.4)-.5; uu=u+n1*(26+900*des)+n2*(14+200*des); vv=v+n2*(10+120*des); m=R(cv2.GaussianBlur(M,(0,0),1.5+14*des),uu,vv)*(Q[2]<1.5)*(.75+.7*(n2+.5)); m=cv2.resize(m.astype(f32),(W,H))[...,None]*a*(1-.65*des); return im*(1-.5*m)+m*np.array([.93,.88,.76],f32)*.88
def _uv_(d,c,pr,w,h):
    from fuego import _uv
    return _uv(d,c,*pr,w,h)
VUELO_N=dict(luz=1.7,amb=.42,nubes=.35,bruma=1/42000,olas=.7,cb=(.40,.44,.48))
vuelo('h06d',[(0,20300,44600,900,15800,40300,0),(.30,20900,42300,1200,16800,38000,0),(.62,26500,27000,2600,28500,16500,100),(1,33800,16800,2100,30700,11900,0)],lambda k:50,(300,20),VUELO_N)
from scipy.interpolate import PchipInterpolator
_kd=PchipInterpolator([0,.26,.75,1],[0,.075,.90,1])
@plano
def H06d(t,D): # el nombre flota en el puerto del sur, se deshace y aparece en el del norte
    k=float(_kd(min(1,t/D))); im,d,c=aire('h06d',k,t,prof=True,gr=dict(sat=.62,exp=.90))
    if t<2.6: im=nombre(im,d,c,((20620,44560,1900),(17220,41560,0),25),sm(0,.35,t),t,ease((t-1.15)/1.45))
    if t>D*.62: im=nombre(im,d,c,((34420,16760,3000),(31520,11660,0),21),sm(D*.70,D*.86,t),t,.35*(1-ease((t-D*.70)/1.)))
    return fin(im,.9)
def _calco(): # papel vegetal con el puerto del norte, a tinta: costa, rayado del agua y el nombre
    from isla import base10 as base
    h=base()[0]; w_,h_=2300,1500; e=8800/1920/1.12 # metros/10 por píxel ≈ la misma escala que la vista
    cx,cy=31100.,11900.; M=np.float32([[e*_c['esc'],0,cx/10-e*_c['esc']*w_*.50],[0,e*_c['esc'],cy/10-e*_c['esc']*h_*.52]])
    a=cv2.warpAffine(h.astype(f32),M,(w_,h_),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=0); ti=(cv2.GaussianBlur(a,(0,0),2.2)>1.5).astype('u1')
    n,lb,st,_=cv2.connectedComponentsWithStats(ti); ti=np.isin(lb,[q for q in range(1,n) if st[q,4]>260]).astype('u1'); df=cv2.distanceTransform(1-ti,cv2.DIST_L2,5); di=cv2.distanceTransform(ti,cv2.DIST_L2,5)
    r=np.random.default_rng(4); g=lambda s:cv2.GaussianBlur(r.normal(0,1,(h_,w_)).astype(f32),(0,0),s)*s*3.5
    pre=.80+.20*np.clip(g(9),-1,1); tin=sm(3.0,1.2,np.abs(df-di))*pre
    for d,g_ in ((13,.55),(25,.42),(39,.30),(55,.20)): tin=np.maximum(tin,sm(1.5,.5,np.abs(df+1.2*g(14)-d))*g_*pre)
    gx=cv2.Sobel(cv2.GaussianBlur(a,(0,0),7),5,1,0);gy=cv2.Sobel(cv2.GaussianBlur(a,(0,0),7),5,0,1); pe=np.hypot(gx,gy); yy,xx=np.mgrid[0:h_,0:w_].astype(f32); an=g(5)
    li=np.zeros((h_,w_),'u1') # plumeado de las laderas: trazos cuesta abajo
    P_=np.percentile(pe[ti>0],55)
    for y in range(8,h_-8,11):
        for x in range(8,w_-8,11):
            x1,y1=x+int(r.integers(-4,5)),y+int(r.integers(-4,5))
            if ti[y1,x1] and pe[y1,x1]>P_ and di[y1,x1]>9: q=min(13,4+6*pe[y1,x1]/P_/1.6); u=(-gx[y1,x1]/pe[y1,x1]*q,-gy[y1,x1]/pe[y1,x1]*q); cv2.line(li,(x1*8,y1*8),(int((x1+u[0])*8),int((y1+u[1])*8)),255,1,cv2.LINE_AA,3)
    tin=np.maximum(tin,li.astype(f32)/255*.50)
    im=Image.new('L',(w_,h_)); d=ImageDraw.Draw(im); f=ft('NewsreaderDisplay-Italic.ttf',112); d.text((w_*.50,h_*.52),"Sarah's Bosom",255,f,'mm',stroke_width=1); le=np.asarray(im,f32)/255; ha=cv2.GaussianBlur(cv2.dilate(le,np.ones((25,25))),(0,0),9); tin=np.maximum(tin*(1-np.clip(ha*1.3,0,1)),le*.96)
    fib=np.clip(cv2.GaussianBlur(r.normal(0,1,(h_,w_)).astype(f32),(0,0),6,sigmaY=1.)*3,-1,1); pap=np.array([.56,.49,.375],f32)*(1+.05*fib+.05*np.clip(g(60),-1,1))[...,None]
    for x in (w_*.335,w_*.668): p=xx-x; pap=pap*(1+.10*np.exp(-(p-3)**2/14)-.13*np.exp(-(p+3)**2/14))[...,None] # dobleces
    bo=np.minimum(np.minimum(xx,w_-xx),np.minimum(yy,h_-yy))+3.*np.clip(g(12),-1,1); return pap,tin,sm(9,11.5,bo)
@plano
def H06e(t,D): # el nombre del norte, en papel, cae sobre la casa del sur: las costas no encajan
    if 'e' not in _c:
        z0=31000.; cx,cy=CASA[0]+900,CASA[1]-300
        c=cam((cx,cy+500,z0),(cx,cy,0),40); im,d=pinta(c,sol(300,24),W=1920,H=1080,ss=2,prof=True,**{**B,'t':2.,'luz':1.9,'nubes':0.,'bruma':1/900000,'olas':.7,'lejos':600000}); X,Y,Z=mundo(d,c); iy,ix=np.unravel_index(np.argmin((X-CASA[0])**2+(Y-CASA[1])**2),X.shape); _c['esc']=abs(float(X[270,700]-X[270,260]))/440/2/10/(8800/1920/1.12)*1.
        im=tono(im,**{**TO,'exp':.95}); im=halo(grada(im,sat=.62,con=1.18,exp=1.05,som=(.0,.008,.018),tin=(1.02,1.,.97)),.7,30,.5); _c['e']=(im.astype(f32),(ix*2+1.,iy*2+1.)); _c['k']=_calco()
    im,(px,py)=_c['e']; pap,tin,al=_c['k']; h_,w_=al.shape; k=ease((t-.05)/2.0); z=mz(1.06,1.16,t/D); ro=mz(-.02,.012,t/D)
    A=cv2.getRotationMatrix2D((px,py),math.degrees(ro),z); A[:,2]+=(mz(0,W*.5-px,.55),mz(0,H*.5-py,.55)); f=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); p=A@np.array([px,py,1.])
    al_=(1-k); an=-.085+.30*al_+ro; q=z*(1+.10*al_); dx,dy=1500*al_,-420*al_; N=np.float32([[q*math.cos(an),-q*math.sin(an),0],[q*math.sin(an),q*math.cos(an),0]]); N[:,2]=np.float32([p[0]+dx,p[1]-78*z+dy])-N[:,:2]@np.float32([w_*.5,h_*.52]); g=lambda x,n=N:cv2.warpAffine(x,n,(W,H),flags=cv2.INTER_AREA)
    m=g(al)[...,None]; S_=N.copy(); S_[:,2]+=(10+70*al_,14+90*al_); so=cv2.GaussianBlur(g(al,S_),(0,0),7+30*al_)[...,None]; o=f*(1-.62*so*(1-m)); tr=np.clip(gris(cv2.GaussianBlur(f,(0,0),1.6+10*al_))*1.25,0,.85)[...,None] # al posarse, el papel deja ver la tierra de debajo
    lz=luz(o,.40,.34,.95,.42,1.05); u=mz(.72,.46,k); pp=g(pap)*lz*(u+(1-u)*1.45*tr); T_=g(tin)[...,None]; pp=pp*(1-T_*.90)+np.array([.10,.065,.045],f32)*T_*.90; o=mezcla(o*lz,pp,m[...,0]*.965)
    b=sm(1.7,2.4,t)*(1+.05*math.sin(t*8.3)+.04*math.sin(t*13.1)); d2=(XX-p[0])**2+(YY-p[1])**2; o=o+(np.exp(-d2/(2*8.**2))*1.3+np.exp(-d2/(2*30.**2))*.60+np.exp(-d2/(2*130.**2))*.22)[...,None]*b*np.array([1.05,.36,.10],f32)
    return rec(fin(o,.95),t)
@plano
def H06f(t,D): # aguanieve sobre la costa y la línea del 4 de septiembre
    if t<2.7: o=gr('f014',[(0,.49,.53,1.10,.035,0,0),(1,.52,.49,1.24,-.035,0,.18)],suave(t/2.7,.1)); return fin(nieve(noche(foto(o,.5,1.2,.95),(.90,.97,1.03),.74,1.25),t,fz=.8,viento=300),.9)
    u=(t-2.7)/(D-2.7); m,cj=pag('073'); X=320+2400*.42; Y=320+2400*.60; q=ruta([(0,X-500,Y+300,math.log(1500),52,-20),(1,X+130,Y+20,math.log(1180),38,-3)]); k=suave(u,.1); return fin(ME.pinta(m,q(k),q(min(1,k+.012)),[(mz(X-700,X+500,k),Y-260,330,620,2.)],ambiente=.35,coc_=22),.9)
HOG=(.142/.983,.553) # la hoguera, sobre los cantos de la orilla
@plano
def H06g(t,D): # playa del norte, de noche: una hoguera pequeña
    k=suave(t/D,.15); o=gr('f043',[(0,.40,.50,1.34,.05,.0,0),(1,.27,.53,1.90,-.05,0,.10)],k); im=noche(o.im,(.62,.80,1.0),.36,1.3); fx,fy=donde(o,*HOG); fx/=W; fy/=H; p=.85+.10*math.sin(t*9)+.07*math.sin(t*17.3); im=im*(1-.6*luz(o,fx,fy,.22+.05*k,0,1.,(1,1,1),asp=1.7))+gris(o.im)[...,None]*luz(o,fx,fy,.24+.05*k,0,1.,(1,1,1),asp=1.7)*np.array([.86,.44,.17],f32)*p
    s=.80*(1+.42*k); x0,y0=fx*W,fy*H; im=humo(im,x0,y0-30*s,x0+190*s,y0-520*s,16*s,t,.30,(.34,.30,.30),7); X=(XX-x0)/(46*s); Y=(y0-YY)/(96*s); n=cv2.resize(Ru(3,hX*.9,hY*1.0+t*330),(W,H))-.5; n2=cv2.resize(Ru(4,hX*2.2,hY*2.0+t*560),(W,H))-.5; q=np.clip(1-Y,0,1); f=np.exp(-((X+(n*1.6+n2*.8)*np.clip(Y,0,1.3))/(.22+.85*q**.8))**2)*sm(-.10,.06,Y)*sm(1.15,.15,Y+n*.9); im=im+(f*p)[...,None]*np.array([1.35,.66,.20],f32)+(np.clip(f-.55,0,1))[...,None]*np.array([.3,.7,.6],f32); return rec(fin(chispas(im,t,34,(fx,fy),.10,3,fz=.8,alto=.55),.95),t)
