# dun6.py: el bote de ramas y la costura
from dunlib import *; from dun5 import grande
for i,(az,nu,lu,ex) in enumerate(((64,.7,1.9,1.05),(80,.9,1.2,1.1),(72,.6,2.2,1.05))): vuelo('v6%d'%i,[(0,13780,18250,alt(13780,18250)+28,17000,17500,150),(1,13830,18240,alt(13830,18240)+30,17000,17520,165)],38,(az,8+4*i),dict(luz=lu,nubes=nu,olas=1.3,bruma=1/22000,sc=(az,8+4*i,nu)),dict(exp=ex))
vuelo('v6g',[(0,14850,18560,1.7,15300,18480,3.0),(1,14856,18561,1.35,15300,18485,2.6)],26,(304,16),dict(luz=2.1,nubes=.8,olas=2.0,bruma=1/20000,sc=(304,16,.8)),dict(exp=1.1))
@plano
def D06a(t,D): # tres amaneceres, cada vez menos aves
    T=D/3; i=min(2,int(t/T)); n=(26,11,3)[i]; k=suave(t/D,.1)
    def f(i,t): return aves(aire('v6%d'%i,k,t+20*i,ss=1),t+7*i,(26,11,3)[i],4+i,.5,.28,.95,1.0,.018)
    im=f(i,t); u=(t-i*T)
    if i<2 and T-u<.45: q=ease((.45-(T-u))/.45); im=im*(1-q)+f(i+1,t)*q
    return fin(im,.6)
@plano
def D06b(t,D):
    def A(t,T): im,o=F_('bote',[(0,.50,.76,3.1,-.12,.02,.4),(1,.42,.74,2.3,.10,0,.2)],suave(t/T,.1)); return im
    def B(t,T): return M('armazon2',dict(sol=mz(3.0,4.2,t/T),cielo=3.0),suave(t/T,.1),dict(cx=.38,cy=.50,z=1.75,px=-.12,py=.03,pz=.2),dict(cx=.50,cy=.50,z=1.08,px=.10,py=-.01,pz=.0))
    return dos(t,D,.42,A,B,.6)
@plano
def D06c(t,D): return M('mesa_a',dict(luz=2.6,cielo=2.3),suave(t/D,.1),dict(cx=.40,cy=.42,z=1.12,px=-.10,py=.02,pz=0),dict(cx=.52,cy=.52,z=1.35,px=.08,py=0,pz=.25))
@plano
def D06d(t,D): return M('mesa_a',dict(luz=mz(2.2,2.9,t/D),cielo=2.2),suave(t/D,.1),dict(cx=.44,cy=.62,z=1.75,px=-.07,py=.02,pz=.1),dict(cx=.53,cy=.66,z=2.35,px=.07,py=0,pz=.35))
@plano
def D06e(t,D): return M('mesa_b',dict(luz=2.6,cielo=2.3),suave(t/D,.1),dict(cx=.62,cy=.60,z=1.95,px=.08,py=.02,pz=.3),dict(cx=.50,cy=.52,z=1.12,px=-.08,py=0,pz=0))
@functools.lru_cache(2)
def _cos():
    L=lambda n,a,b:capa._aces(np.clip(np.load(f'/tmp/m/m3/{n}_luz.npy').astype(f32)*a+np.load(f'/tmp/m/m3/{n}_cielo.npy').astype(f32)*b,0,None),2.1).astype(f32); import json; return L('lisa',1.8,1.5),L('cose',1.8,1.5),np.load('/tmp/m/dun/orden.npy'),json.load(open('/tmp/m/dun/puntadas.json'))
@functools.lru_cache(3)
def cosido(n):
    a,b,o,_=_cos(); m=((o>0)&(o<=n)).astype(f32); d=np.abs(b-a).max(2)>.02; m=cv2.dilate(m,np.ones((3,3),np.uint8)); q=cv2.dilate(((o>0)&(o<=n)).astype(np.uint8),np.ones((17,17),np.uint8)); nq=cv2.dilate((o>n).astype(np.uint8),np.ones((5,5),np.uint8)); s=(q>0)&(nq==0); m=cv2.GaussianBlur(np.maximum(m,s.astype(f32)),(0,0),1.)[...,None]; return np.ascontiguousarray((a*(1-m)+b*m).astype(f32))
def aguja(im,o,u,v,ang,t,hun,ult): # aguja de hueso con su hilo
    x,y=donde(o,u,v); L=250; y=y+0; a=math.radians(ang); dx,dy=math.cos(a),math.sin(a); s=np.linspace(0,1,24); w=15*np.sqrt(np.clip(s,0,1))*(1-.12*s)+.6; P=np.stack([x+dx*L*s-hun*dx,y+dy*L*s-hun*dy],1); N_=np.array([-dy,dx]); A=P+N_*w[:,None]; B=P-N_*w[:,None]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.r_[A,B[::-1]]*8)],255,cv2.LINE_AA,3); e=P[-3]; cv2.ellipse(m,(int(e[0]*8),int(e[1]*8)),(9*8,4*8),ang,0,360,0,-1,cv2.LINE_AA,3)
    so=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,-16],[0,1,26]]),(W,H)),(0,0),9).astype(f32)[...,None]/255*.6; im=im*(1-so); q=((XX-x)*N_[0]+(YY-y)*N_[1])/15; sh=np.clip(.78-.42*q,.2,1.1)[...,None]*np.array([.86,.80,.66],f32)*(.92+.08*np.sin(((XX-x)*dx+(YY-y)*dy)/9)[...,None]); m=cv2.GaussianBlur(m,(0,0),.7).astype(f32)[...,None]/255; im=im*(1-m)+sh*m
    c=np.zeros((H,W),np.uint8); u_=np.linspace(0,1,40)[:,None]; p0,p3=e,np.array(ult,float); p1=e+np.array([dx,dy])*190+np.array([0,40]); p2=p3+np.array([330.,250.+20*math.sin(t*2)]); C=(1-u_)**3*p0+3*(1-u_)**2*u_*p1+3*(1-u_)*u_**2*p2+u_**3*p3; cv2.polylines(c,[np.int32(C*8)],False,255,7,cv2.LINE_AA,3); s2=cv2.GaussianBlur(cv2.warpAffine(c,np.float32([[1,0,-10],[0,1,18]]),(W,H)),(0,0),6).astype(f32)[...,None]/255*.45; im=im*(1-s2); c=c.astype(f32)[...,None]/255; return im*(1-c)+np.array([.80,.76,.66],f32)*c
@plano
def D06f(t,D):
    T0,T1=D*.10,D*.70; k=np.clip((t-T0)/(T1-T0),0,1); n=225*k; i=int(n); P_=_cos()[3]; u,v=P_[min(224,i)][0]; K=ruta([(0,.24,.52,2.7,-.06),(.28,.42,.52,2.45,.0),(.45,.62,.53,2.3,.05),(.62,.50,.58,2.0,0),(1,.50,.46,1.10,.05)]); q=K(suave(t/D,.05)); cx=q[0]; o=mesa3('cose',{},cx=cx,cy=q[1],z=q[2],px=q[3],py=0,pz=.05,img=cosido(i)); im=o.im; a=sm(D*.74,D*.70,t)
    if k<1:
        f=n-i; w=P_[min(224,i)][1]; h=math.sin(math.pi*f); u,v=mz(P_[min(224,i)][0][0],w[0],f),mz(P_[min(224,i)][0][1],w[1],f); im=aguja(im,o,u,v,-38+6*math.sin(t*5),t,16-34*h,donde(o,*P_[max(0,min(224,i)-1)][1]))
    b=sm(D*.60,D*.68,t)*sm(D,D-.35,t); im=fin(im,.85); return texto(im,'En la tele: pulsa arriba en el mando',960,975,76,b,'ibmplexsans_IBMPlexSans.ttf') if b>0 else im
@plano
def D06g(t,D): # a ras de agua, junto al bote
    k=suave(t/D,.1); im,d,c=mar('v6g',k,t); r,z=balanceo(t*1.1,1,1.5); return fin(lona_en(im,d,c,14878+.6*t,18555.5,t,'a',s=1,ritmo=.42,exp=.45,bru=.03),.7)
