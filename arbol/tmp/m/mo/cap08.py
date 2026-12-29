from util import *; import mesa as ME,os
from fuego import *
from cap04 import rec
from cap05 import AMB,CASA,punto,pantalla
from cap06 import pag
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
def quema(im): # las luces altas conservan su color en vez de virar a amarillo
    m=im.max(2,keepdims=True); n=np.where(m>.80,.80+.20*(1-np.exp(-(m-.80)/.20)),m); return im*(n/np.maximum(m,1e-4))
def G(nom,K,k,lx,ly,r=.5,am=.42,fz=1.,fr=(.50,.62,.74),ca=(1.,.86,.66)): o=gr(nom,K,k); return fin(quema(grabado(o,fr,ca)*luz(o,lx,ly,r,am,fz))),o
def F(nom,K,k,sat=.5,con=1.2,exp=.82,**g): o=gr(nom,K,k); return foto(o,sat,con,exp,**g),o
def cl(n,alt=None): return n if os.path.exists(D_+f'clips/{n}.mp4') else alt
def M3(nom,pe,k,A,B,**g): return fin(mesa3(nom,pe,**{q:mz(A[q],B[q],k) for q in A},**g).im,.9)
def lee(n,K,k,t,L,am=.35,vi=.85,coc=22): # página impresa: K=(k, u, v, ancho visible, inclinación, giro) con u,v en fracción del ancho
    m,cj=pag(n); q=ruta([(a,320+2400*u,320+2400*v,math.log(z),i,g) for a,u,v,z,i,g in K]); return fin(ME.pinta(m,q(k),q(min(1,k+.006)),[(320+2400*u,320+2400*v,h,r,f) for u,v,h,r,f in L],ambiente=am,coc_=coc),vi)
def fuerza(t): import velita; velita.T[0]=t; return 1+.05*math.sin(t*8.3)+.04*math.sin(t*13.1+1)
def desen(im,s): # desenfoque de objetivo: disco, en luz lineal, para que las luces se abran en vez de emborronarse
    if s<.5: return im
    k=8 if s>34 else 4 if s>9 else 2 if s>3 else 1; a=np.clip(im,0,1)**2.2; a=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA) if k>1 else a; r=s/k; n=int(math.ceil(r)); y,x=np.mgrid[-n:n+1,-n:n+1]; d=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); a=cv2.GaussianBlur(cv2.filter2D(a.astype(np.float32),-1,d/d.sum(),borderType=cv2.BORDER_REPLICATE),(0,0),max(.4,r*.16)); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC) if k>1 else a; return np.clip(a,0,1)**(1/2.2)
@plano
def H08a(t,D): # dos mesas: la llena y la casi vacía
    if t<5.35: # la llama del tizón se vuelve la del farol: se funden, el foco se asienta y la cámara se aparta hasta descubrir la mesa llena
        q=1-math.exp(-1.15*t); k=(q+.05*t)/(1-math.exp(-1.15*5.35)+.05*5.35); im=M3('h08a',dict(llama=(1.1+.7*(1-k))*fuerza(t),cal=mz(.55,1.,k),frio=mz(.45,.8,k)),k,dict(cx=.42,cy=.29,z=2.3,px=-.12,py=.02,pz=.25,rol=-.012),dict(cx=.51,cy=.50,z=1.08,px=.10,py=-.02,pz=.0,rol=.006))
        if t<1.0: s_=58*(1-sm(.16,1.05,t))**1.3; im=desen(im.astype(f32),s_) # el foco se va del fuego, y al volver es la vela
        if t<.60:
            from cap07 import cerca; D7=492/30; ce=cerca(np.zeros((H,W,3),f32),D7+t,D7); z=math.exp(1.0*(t+1/30)); m=sm(0,.60,t); ax,ay=1000-140*m,600-300*m; ce=cv2.warpAffine(ce,np.float32([[z,0,ax-z*1000],[0,z,ay-z*600]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); ce=desen(fin(ce,.9).astype(f32),70*sm(0,.40,t)); m=sm(.18,.60,t); im=im*m+ce*(1-m)
        return im
    k=suave((t-5.35)/(D-5.35),.12); return M3('h08g',dict(cal=1.45,frio=1.25),k,dict(cx=.53,cy=.50,z=1.05,px=.10,py=0,pz=0,rol=.01),dict(cx=.50,cy=.53,z=1.30,px=-.06,py=0,pz=.25,rol=-.004))
@plano
def H08b(t,D): # la lámpara se acerca a la mesa llena
    k=suave(t/D,.15); return M3('h08a',dict(llama=1.7*fuerza(t),cal=mz(.75,.25,k),frio=.55),k,dict(cx=.22,cy=.36,z=1.75,px=.10,py=0,pz=.1),dict(cx=.33,cy=.33,z=2.0,px=-.08,py=0,pz=.35))
@plano
def H08c(t,D): # la casa de noche; el capitán y las normas
    f=fuerza(t)
    if t<4.1: k=suave(t/4.1,.1); im,o=G('c025',[(0,.42,.50,1.05,.10,0,0),(1,.33,.50,1.42,-.07,0,.3)],k,.30,.42,.6,.52,1.15*f,(.40,.48,.58),(1.06,.80,.54)); return im
    if t<6.2: k=suave((t-4.1)/2.1,.1); im,o=G('c025',[(0,.80,.55,1.75,-.08,0,0),(1,.74,.52,2.05,.08,0,.2)],k,.55,.30,.55,.50,1.2*f,(.40,.48,.58),(1.06,.80,.54)); return im
    k=suave((t-6.2)/(D-6.2),.1); im,o=G('c031',[(0,.50,.36,1.05,-.09,.03,0),(1,.50,.44,1.32,.09,-.02,.3)],k,mz(.7,.55,k),.4,.6,.50,1.2*f,(.40,.48,.58),(1.06,.80,.54)); return im
@plano
def H08d(t,D): # jabón, lámpara, zapatos… y la forja
    f=fuerza(t)
    if t<1.0: k=t/1.0; return M3('h08a',dict(llama=1.2*f,cal=1.1,frio=.6),k,dict(cx=.62,cy=.76,z=2.1,px=.09,pz=0),dict(cx=.63,cy=.74,z=2.35,px=-.05,pz=.2))
    if t<1.75: k=(t-1.)/.75; return M3('h08a',dict(llama=1.9*f,cal=.35,frio=.45),k,dict(cx=.42,cy=.28,z=2.5,px=-.08,pz=0),dict(cx=.42,cy=.25,z=2.9,px=.05,pz=.2))
    if t<2.65: k=(t-1.75)/.9; im,o=G('c031',[(0,.36,.86,1.7,.08,0,0),(1,.44,.84,1.95,-.05,0,.2)],k,.5,.5,.5,.42,1.); return im
    if t<4.45: u=t-2.65; im=Clip('forja1',.8)(u)*(1-.93*sm(.70,.82,YY/H)*(1-sm(.20,.42,XX/W)))[...,None]*(1-.6*(1-sm(.0,.34,YY/H))*(1-sm(.25,.5,XX/W)))[...,None]; return fin(chispas(grada(zoom(im,1.03+.06*u,.5,.5),.55,1.25,.95),u,40,(.5,.7),.3,4,fz=.5),.9)
    k=suave((t-4.45)/(D-4.45),.1); im,o=G('c040',[(0,.52,.50,1.35,.10,0,0),(1,.60,.45,1.70,-.08,0,.35)],k,.58,.42,.42,.42,1.4*f,(.34,.42,.52),(1.12,.76,.44)); return chispas(im,t,46,(.62,.60),.16,8,fz=.9,alto=.5)
@plano
def H08e(t,D): # raíces, lapas, frío; el grupo se divide en la niebla
    if t<2.3: k=suave(t/2.3,.1); im,o=F('f038',[(0,.5,.62,1.05,.08,0,0),(1,.5,.72,1.28,-.08,0,.3)],k); return fin(lluvia(im,t,.20),.9)
    if t<4.7: k=suave((t-2.3)/2.4,.1); im,o=F('f010',[(0,.42,.62,1.25,-.09,0,0),(1,.56,.60,1.42,.09,0,.3)],k,.45,1.25,.80); return fin(lluvia(im,t,.22),.9)
    if t<8.0: u=t-4.7; im=Clip('hirc1',2.6)(u); im=grada(zoom(im,1.42+.06*u/3,.5,.10),.45,1.15,.86); n=niebla2(t); a=(.10+.55*sm(.25,.85,n))[...,None]; return fin(im*(1-a)+np.array([.56,.60,.63],f32)*a,.9)
    u=t-8.; im=Clip('hirc3',1.)(u); im=grada(zoom(im,1.02+.07*u/3,.5,.5),.40,1.15,.84); n=niebla2(t,3.,9); a=np.clip(sm(.7-1.0*u/3.2,1.35-.95*u/3.2,n)*.93,0,1)[...,None]; return fin(im*(1-a)+np.array([.50,.55,.59],f32)*a,.9)
@plano
def H08f(t,D): # la carta: solo quedan legibles tres nombres
    e=sm(.8,2.4,t); u=float(np.interp(t,[0,.6,1.6,2.5,4.2,D],[.60,.60,.55,.30,.80,.82])); q=[np.interp(x,[0,.6,1.6,2.5,4.2,D],[.60,.60,.55,.30,.80,.82]) for x in np.linspace(t-.55,t+.55,15)]; u=float(np.mean(q)); k=suave(t/D,.12); return lee('190',[(0,.50,.40,1750,40,6),(.45,.44,.355,1300,32,2),(1,.785,.318,1080,27,-2)],k,t,[(u,.265,300,mz(1000,380,e),2.1)],am=mz(.45,.15,e))
@plano
def H08g(t,D): # unos tenían un barco en la puerta; los otros, cerillas
    if t<4.0: k=suave(t/4.0,.12); return M3('h08a',dict(llama=1.2*fuerza(t),cal=mz(1.1,.4,k),frio=.9),k,dict(cx=.60,cy=.45,z=1.5,px=.12,pz=.3,rol=.01),dict(cx=.42,cy=.52,z=1.15,px=-.12,pz=.0,rol=-.01))
    if t<7.45: k=suave((t-4.)/3.45,.1); im,o=G('c013',[(0,.50,.70,1.05,.08,0,0),(1,.56,.52,1.35,-.08,0,.35)],k,.60,.42,.7,.62,1.1,(.56,.68,.80),(1.,.84,.62)); return im
    k=suave((t-7.45)/(D-7.45),.12); return M3('h05e',dict(cal=.25+.9*sm(8.2,9.6,t)*fuerza(t),frio=1.9),k,dict(cx=.42,cy=.50,z=1.10,px=.08,pz=0),dict(cx=.55,cy=.46,z=1.55,px=-.08,pz=.3))
