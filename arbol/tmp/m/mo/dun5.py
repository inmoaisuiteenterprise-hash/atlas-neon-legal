# dun5.py: fuego, aves, y la isla por dentro
from dunlib import *
NEV=lambda im,t,fz=.6: nieve(im,t,360,8,fz,150)
def corte(k,K,t,fuego=1.,frio=1.,rasa=.85,exp=2.3): # isla en corte: lienzo cuadrado, de la tormenta de arriba a la llama de abajo
    cx,cy,z=ruta(K)(k)[:3]; return mesa3('corte',dict(fuego=fuego*(1+.10*math.sin(t*7.3)+.07*math.sin(t*12.7+1)),frio=frio,rasa=rasa),cx=cx,cy=cy,z=z,px=.10*math.sin(k*2-1),py=0,pz=.15*k,exp=exp)
def tormenta(im,o,t,suelo=.40,fz=.40): # la lluvia cae solo por encima del suelo
    y=(o.v-suelo); m=up(sm(.03,-.05,y).astype(f32))[...,None]; q=lluvia(im,t,fz,.30); return im*(1-m)+q*m
@plano
def D05a(t,D): k=suave(t/D,.1); return M('cer_c6',dict(luz=1.3,cielo=1.2),k,dict(cx=.62,cy=.36,z=2.1,px=-.08,py=.02,pz=.0),dict(cx=.60,cy=.44,z=1.65,px=.08,py=0,pz=.2))
@plano
def D05b(t,D): # prende una cerilla; y el mismo fuego pasa de la mañana a la noche, y a la nieve
    def A(t,T): return fin(cli('v087_1',t,0.,sat=.9,con=1.05,exp=1.0,z=1.95+.06*t/T,cx=.42,cy=.12),.7)
    def B(t,T): # la misma lumbre: mañana, noche y nieve
        k=t/T; im=cli('v065_0',t,.3,sat=.95,con=1.05,exp=1.0,z=2.15+.12*k,cx=.555+.01*math.sin(t*.4),cy=.42); g=gris(im)[...,None]; m=1-sm(.12,.40,k); s=sm(.58,.80,k); am=np.array([.20,.25,.30],f32)*m+np.array([.035,.05,.085],f32)*(1-m)+np.array([.10,.13,.17],f32)*s*(1-m); fr=np.clip(1-g*2.2,0,1); n=niebla2(t,3.2,9,40,6)[...,None]; im=im*(.22+.78*sm(.10,.45,g))+am*fr*(.55+.8*n); return fin(nieve(im,t,420,8,.85*sm(.55,.78,k),190),.75)
    return dos(t,D,.33,A,B,.7)
vuelo('v5b',[(0,13250,18447,alt(13250,18447)+3.2,13290,18418,alt(13268,18432)+2.2),(1,13253,18442,alt(13253,18442)+2.8,13290,18418,alt(13268,18432)+2.0)],46,(304,16),dict(luz=1.9,nubes=.8,olas=1.4,sc=(304,16,.8),bruma=1/30000),dict(exp=1.0))
vuelo('v5c',[(0,14300,17000,40,14600,13000,420),(1,14300,16950,42,14700,13000,430)],40,(328,12),dict(luz=2.2,nubes=.6,olas=1.6,sc=(328,12,.7),bruma=1/20000),dict(exp=1.05))
vuelo('v5d',[(0,14300,16900,60,14200,12000,20),(1,14300,16800,58,14200,12000,40)],34,(328,12),dict(luz=2.1,nubes=.8,olas=1.7,sc=(328,12,.8),bruma=1/18000),dict(exp=1.05))
def grande(im,x,y,e,t,ro=0.,a=1.,col=(.05,.055,.065),lona=False): # albatros planeando: alas largas y estrechas, casi quietas
    m=np.zeros((H,W),np.uint8); b=np.zeros((H,W),np.uint8); fl=.10*math.sin(t*1.3)+.05*math.sin(t*2.9); c_,s_=math.cos(ro),math.sin(ro); T=lambda P:np.int32(np.array([(x+(p*c_-q*s_)*e,y+(p*s_+q*c_)*e) for p,q in P])*8)
    u=np.linspace(-1,1,41); h=-(.16+fl)*np.abs(u)**.9+.20*np.maximum(0,np.abs(u)-.45)**1.4; w=.060*(1-np.abs(u)**3.2)*(1-.25*np.abs(u))+.006; L=np.stack([u,h-w*.45],1); R=np.stack([u,h+w*.75],1)[::-1]; cv2.fillPoly(m,[T(np.r_[L,R])],255,cv2.LINE_AA,3)
    an=np.linspace(0,6.283,40); cv2.fillPoly(m,[T(np.stack([.045*np.cos(an),.004+.085*np.sin(an)],1))],255,cv2.LINE_AA,3)
    if lona: cv2.polylines(b,[T([(.03,.05),(.045+.01*math.sin(t*6),.085),(.03+.02*math.sin(t*6+1),.125)])],False,235,max(1,int(.022*e)),cv2.LINE_AA,3)
    s=max(.6,e*.004); m=cv2.GaussianBlur(m,(0,0),s).astype(f32)[...,None]/255*a; b=cv2.GaussianBlur(b,(0,0),s).astype(f32)[...,None]/255*a; im=im*(1-m)+np.array(col,f32)*m; return im*(1-b)+np.array([.56,.55,.52],f32)*b
@plano
def D05c(t,D): k=t/D; im=aire('v5c',suave(k,.1),t); im=aves(im,t,16,21,.62,.30,.8,.9,.02); return fin(grande(im,mz(520,1330,k),470-70*math.sin(k*2.6),mz(260,330,k),t,-.16+.12*math.sin(t*.8)),.6)
@plano
def D05d(t,D): k=ease(t/D); q=t/D; im=aire('v5d',suave(q,.1),t); e=330*math.exp(-4.2*q); a=1-sm(.80,.97,q); return fin(grande(im,mz(760,1090,1-math.exp(-2.4*q)),mz(600,400,1-math.exp(-2.6*q)),max(3,e),t,.18*math.sin(t*.7),a,lona=e>26),.6)
@plano
def D05e(t,D): k=suave(t/D,.1); im=M('pap_dia',dict(lam=mz(1.35,1.0,k),frio=mz(.9,1.8,k)),k,dict(cx=.62,cy=.56,z=1.10,px=-.07,py=.02,pz=.0),dict(cx=.68,cy=.50,z=1.45,px=.07,py=0,pz=.2)); return fin(nieve(im,t,220,5,.55*sm(.35,.8,t/D),60),.6)
KA=[(0,.50,.20,1.25),(.4,.50,.34,1.30),(1,.53,.63,1.62)]
@plano
def D05f(t,D): k=suave(t/D,.1); o=corte(k,KA,t,mz(.4,1.,k),1.3); return fin(tormenta(o.im,o,t),.8)
@plano
def D05g(t,D): k=suave(t/D,.12); o=corte(k,[(0,.53,.63,1.62),(.5,.52,.60,1.38),(1,.50,.50,1.02)],t+3,1.05,1.3); return fin(tormenta(o.im,o,t+3),.8)
@plano
def D05h(t,D):
    def A(t,T): k=suave(t/T,.1); o=corte(k,[(0,.46,.24,1.75),(1,.52,.30,1.65)],t+1,.7,1.6,.6); im,f=rayo(o.im,t,[T*.45],fz=.6); return fin(tormenta(im,o,t+1,fz=.5),.8)
    def B(t,T): k=suave(t/T,.1); o=corte(k,[(0,.55,.64,2.15),(1,.52,.66,1.95)],t+9,1.15,.9); return fin(o.im,.8)
    return dos(t,D,.42,A,B,.4)
@plano
def D05i(t,D): im,o=F_('chozas',[(0,.45,.45,1.05,-.09,0,0),(.5,.66,.62,1.55,.02,0,.2),(1,.80,.70,2.35,.10,-.01,.5)],suave(t/D,.1),con=1.10,exp=1.0); return im
@plano
def D05j(t,D): im,o=F_('campa',[(0,.62,.72,1.9,.09,.03,.3),(.5,.66,.48,1.6,.02,0,.15),(1,.72,.24,2.3,-.06,-.01,0)],suave(t/D,.1),con=1.10,exp=1.0); return im
