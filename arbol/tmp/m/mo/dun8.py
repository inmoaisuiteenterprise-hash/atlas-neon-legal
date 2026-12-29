# dun8.py: el barco que venía directo
from dunlib import *; from dun7 import *

G_=(13690,18230)
AT=dict(luz=2.0,nubes=.6,olas=1.3,bruma=1/40000,sc=(328,8,.6))
vuelo('v8a',[(0,13780,18080,alt(13780,18080)+9,13500,12000,60),(1,13776,18070,alt(13776,18070)+9,13500,12000,80)],24,(328,9),AT,dict(exp=1.1))
vuelo('v8b',[(0,13776,18010,alt(13776,18010)+7,13590,15300,20),(1,13776,18004,alt(13776,18004)+7,13590,15300,14)],13,(328,9),AT,dict(exp=1.1))
vuelo('v8c',[(0,15000,16900,330,13700,18050,215),(1,14930,16850,315,13700,18050,225)],24,(328,9),{**AT,'olas':1.2,'amb':1.15},dict(exp=1.1))
vuelo('v8f',[(0,13900,14600,8,13620,18100,190),(1,13880,14560,10,13620,18100,180)],26,(328,14),dict(luz=.75,amb=.75,nubes=.8,olas=1.4,noche=.66,bruma=1/9000,sc=(328,16,.8)),dict(exp=1.25,sat=.55))
vuelo('v8g',[(0,13780,18080,alt(13780,18080)+9,13500,12000,60),(1,13776,18070,alt(13776,18070)+9,13500,12000,80)],24,(64,12),dict(luz=1.2,nubes=.9,olas=1.3,bruma=1/11000,sc=(64,12,.9)),dict(exp=1.1,sat=.4))
vuelo('v8i',[(0,14700,18600,1500,14250,14500,0),(1,14300,18450,1330,14250,14450,0)],36,(328,30),dict(luz=1.9,nubes=.3,olas=1.4,bruma=1/40000),dict(exp=1.1))
vuelo('v8j',[(0,13900,13400,15,13550,18100,190),(1,13880,13460,17,13560,18100,185)],17,(256,10),dict(luz=1.5,nubes=.8,olas=1.6,bruma=1/7500,sc=(256,8,.8)),dict(exp=1.15,sat=.45))
ANG=[0,4,8,12,16,20,25,30,36,42,48,54,60,66,72,78,84,90,96,102]
def barco(im,d,c,x,y,g,t,esp=False,**k): # g = cuánto ha girado, en grados
    g=min(102,max(0,g)); j=[a for a in ANG if a<=g and os.path.exists(SP+'agosto_%03d.npy'%a)]; h=[a for a in ANG if a>=g and os.path.exists(SP+'agosto_%03d.npy'%a)]; a,b=max(j),min(h); f=0 if a==b else (g-a)/(b-a); r,z=balanceo(t*.7,1,.6); S=spr('agosto_%03d'%a)*(1-f)+spr('agosto_%03d'%b)*f if f>.02 else spr('agosto_%03d'%a); return pega(im,d,c,S,(x,y,z),80.,17,r*.4,agua=.5+17/80-.004,t=t,esp=esp,**k)
BX=lambda s:13560+0*s; BY=lambda s:14600+2.4*s # el barco se acerca: s segundos
@plano
def D08a(t,D): k=suave(t/D,.1); im,d,c=mar('v8a',k,t,ss=1); return fin(barco(im,d,c,13580,11200+8*t,0,t,exp=.55,bru=.40,col=(.66,.60,.52)),.6)
@plano
def D08b(t,D): k=suave(t/D,.1); im,d,c=mar('v8b',k,t,ss=1); return fin(barco(im,d,c,13585,14900+110*t,0,t,exp=.62,bru=.14,col=(.66,.60,.52)),.6)
@plano
def D08c(t,D):
    def A(t,T): k=t/T; im=cli('v065_1',t,1.,sat=.95,con=1.1,exp=1.05,z=2.0+.25*k,cx=.53,cy=.40); g=gris(im)[...,None]; return fin(im*(.25+.75*sm(.10,.42,g)),.8)
    def B(t,T):
        k=suave(t/T,.1); im,d,c=mar('v8c',k,t+4,ss=1); X,Y=13618,18082; z=alt(X,Y); g=.55+.45*ease(sm(0,.6,t/T)); im=humo_en(im,d,c,(X,Y,z+3),300*g,190*g,14,t+3,.93,(.60,.57,.53),vel=80); return fin(hoguera_en(im,d,c,(X,Y,z-1),15+7*g,t),.6)
    return dos(t,D,.36,A,B,.4)
@plano
def D08d(t,D): k=suave(t/D,.1); im,d,c=mar('v8b',k,t+6,ss=1); return fin(barco(im,d,c,13588,15900+70*t,0,t+6,exp=.62,bru=.08,col=(.66,.60,.52)),.6)
@plano
def D08e(t,D): k=suave(t/D,.1); im,d,c=mar('v8b',k,t+8,ss=1); return fin(barco(im,d,c,13588+14*t,16080+10*t,102*ease(t/D*.96),t+8,exp=.62,bru=.08,col=(.66,.60,.52)),.6)
@plano
def D08f(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v8f',k,t,ss=1); im=im*np.array([.50,.56,.68],f32); im=hoguera_en(im,d,c,(13618,18082,alt(13618,18082)),24,t,luzr=.9); return fin(humo_en(im,d,c,(13618,18082,alt(13618,18082)+14),230,120,24,t,.45,(.30,.27,.25)),.7)
    def B(t,T): return fin(aire('v8g',suave(t/T,.1),t,ss=1),.7)
    return dos(t,D,.54,A,B,.7)
@plano
def D08g(t,D): return M('pap_cita',dict(lam=1.3,frio=1.1),suave(t/D,.1),dict(cx=.44,cy=.40,z=1.12,px=-.07,py=.02,pz=0),dict(cx=.44,cy=.42,z=1.36,px=.06,py=0,pz=.2))
@plano
def D08h(t,D): return M('pap_reg',dict(lam=1.3,frio=1.2),suave(t/D,.1),dict(cx=.42,cy=.38,z=1.15,px=-.08,py=.02,pz=0),dict(cx=.44,cy=.50,z=1.75,px=.06,py=0,pz=.25))
ZZ=np.array([(15900,11200),(13100,12700),(15500,14000),(13300,15100),(14700,15750)],float)
@plano
def D08i(t,D): # la estela en zigzag
    k=suave(t/D,.1); im,d,c=mar('v8i',k,t); L=np.r_[0,np.cumsum(np.hypot(*np.diff(ZZ,axis=0).T))]; q=(.16+.70*ease(t/D))*L[-1]; s=np.linspace(0,q,260); x,y=np.interp(s,L,ZZ[:,0]),np.interp(s,L,ZZ[:,1]); x,y=[cv2.GaussianBlur(np.pad(v,12,'edge')[None],(0,0),3)[0][12:-12] for v in (x,y)]; m=np.zeros((H,W),np.uint8)
    for i in range(1,len(s)):
        a,b=donde_(c,x[i-1],y[i-1],0),donde_(c,x[i],y[i],0)
        if min(a[2],b[2])<10: continue
        e=(q-s[i])/L[-1]; cv2.line(m,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),int(215*math.exp(-e*1.1)),max(2,int((9+34*e)*c[12]/b[2])),cv2.LINE_AA,3)
    n=up(nube(t*3,0,.42,33,10)); w=cv2.GaussianBlur(m,(0,0),2.2).astype(f32)/255*np.clip(.45+1.0*n,0,1); im=im*(1-w[...,None]*.8)+np.array([.80,.86,.88],f32)*w[...,None]*.8; dx=x[-1]-x[-8]; j='vela' ; return fin(pega(im,d,c,'agosto_090' if os.path.exists(SP+'agosto_090.npy') else 'agosto_000',(x[-1],y[-1],0),150.,30,0,exp=1.1,esp=dx>0),.6)
def niebla_ladera(im,d,c,t,q=1.): # humo y niebla se confunden en la ladera
    n=niebla2(t,2.4,13,18,2); a=sm(4200,4700,d)*np.clip(sm(.30,.80,n)*.95,0,.9)*sm(0,1,q); y0=donde_(c,13640,18060,250)[1]; a=a*np.exp(-((YY-y0)/230)**2)[...]; a=a[...,None].astype(f32); return im*(1-a)+np.array([.56,.58,.59],f32)*a
def cubierta(t,D,v0=0.):
    k=suave(t/D,.1); im,d,c=mar('v8j',k,t+v0,ss=1); X,Y=13618,18082; z=alt(X,Y); im=humo_en(im,d,c,(X,Y,z),190,170,30,t+v0,.62,(.60,.61,.61),vel=34); im=niebla_ladera(im,d,c,t+v0); return im
@plano
def D08j(t,D): return fin(cubierta(t,D),.7)
@plano
def D08k(t,D):
    import dun6; i=226; k=suave(t/D,.1); o=mesa3('cose',{},cx=mz(.70,.76,k),cy=.33,z=mz(3.3,3.0,k),px=mz(-.07,.07,k),py=0,pz=.05,img=dun6.cosido(0)); f=(t*.75)%1; u,v=.735,.455; return fin(dun6.aguja(o.im,o,u+.010*f,v,-52+8*math.sin(t*4),t,14-90*math.sin(math.pi*f),donde(o,.722,.45)),.85)
