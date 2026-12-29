# dun7.py: el primer viaje, seis cerillas
from dunlib import *
MA7=dict(luz=2.0,nubes=.8,olas=1.7,bruma=1/16000,sc=(328,12,.8))
vuelo('v7a',[(0,14370,18300,13,14460,18262,3),(1,14376,18297,9,14472,18257,3)],24,(328,12),MA7,dict(exp=1.1))
vuelo('v7b',[(0,14300,18320,60,16400,17650,110),(1,14360,18300,56,16400,17600,120)],34,(256,6),dict(luz=1.7,amb=.55,nubes=.8,olas=1.3,noche=.35,bruma=1/14000,sc=(256,8,.8)),dict(exp=1.15))
for i,(az,nu) in enumerate(((64,.9),(304,.7),(80,.9))): vuelo('v7c%d'%i,[(0,13780,18250,alt(13780,18250)+32,17000,17350,190),(1,13800,18246,alt(13800,18246)+34,17000,17330,200)],28,(az,12),dict(luz=(1.3,1.9,1.1)[i],nubes=nu,olas=1.3,bruma=1/13000,sc=(az,12,nu)),dict(exp=1.12))
vuelo('v7d',[(0,13800,18246,alt(13800,18246)+34,17000,17330,200),(1,13830,18240,alt(13830,18240)+36,17000,17260,230)],26,(328,16),dict(luz=2.2,nubes=.6,olas=1.3,bruma=1/22000,sc=(328,16,.6)),dict(exp=1.1))
vuelo('v7h',[(0,14500,23500,2500,25500,16500,100),(.6,17500,21000,2700,28000,15000,100),(1,19800,19300,2500,29500,14000,50)],48,(300,24),dict(luz=2.0,nubes=.3,olas=1.0,bruma=1/90000,lejos=90000),dict(exp=1.05))
vuelo('v7i',[(0,21000,18200,900,28500,14600,150),(.5,24600,16300,860,30500,13600,60),(1,27600,14800,620,32000,13000,40)],50,(300,24),dict(luz=2.1,nubes=.5,olas=1.0,bruma=1/70000,lejos=90000),dict(exp=1.05))
HUM=(22150,15800)
@plano
def D07a(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v7a',k,t); return fin(lona_en(im,d,c,14442+1.0*t,18271-.4*t,t,'a',exp=1.2,bru=.04),.7)
    def B(t,T): return M('cer_c6',dict(luz=1.6,cielo=1.4),suave(t/T,.1),dict(cx=.52,cy=.58,z=1.15,px=-.07,py=.02,pz=0),dict(cx=.56,cy=.48,z=1.45,px=.07,py=0,pz=.25))
    return dos(t,D,.66,A,B,.4)
@plano
def D07b(t,D): return fin(aire('v7b',suave(t/D,.1),t,ss=1),.6)
@plano
def D07c(t,D):
    T=[0,D*.40,D*.66,D]; k=suave(t/D,.1); i=0 if t<T[1] else 1 if t<T[2] else 2; f=lambda i:aire('v7c%d'%i,k,t+9*i,ss=1); im=f(i); r=T[i+1]-t
    if i<2 and r<.5: q=ease((.5-r)/.5); im=im*(1-q)+f(i+1)*q
    return fin(im,.6)
@plano
def D07d(t,D):
    def A(t,T): k=suave(t/T,.1); im,d,c=mar('v7d',k,t,ss=1); g=ease(sm(.0,.7,t/T)); return fin(humo_en(im,d,c,(*HUM,alt(*HUM)),60+520*g,300*g,62,t,.85,(.80,.79,.76),vel=40),.6)
    def B(t,T): k=suave(t/T,.1); im,d,c=mar('v7a',k,t+30); return fin(lona_en(im,d,c,14458-1.0*t,18262+.5*t,t,'v',exp=1.3,bru=.03),.7)
    return dos(t,D,.50,A,B,.5)
@plano
def D07e(t,D): return M('remo',dict(luz=1.7,cielo=1.5),suave(t/D,.1),dict(cx=.40,cy=.50,z=1.08,px=-.09,py=.0,pz=0),dict(cx=.52,cy=.48,z=1.32,px=.07,py=0,pz=.2))
@plano
def D07f(t,D): return M('remo',dict(luz=1.9,cielo=1.4),suave(t/D,.1),dict(cx=.62,cy=.47,z=1.8,px=-.07,py=.0,pz=.1),dict(cx=.80,cy=.45,z=2.7,px=.05,py=0,pz=.35))
@plano
def D07g(t,D): return M('cer_c2',dict(luz=1.7,cielo=1.4),suave(t/D,.1),dict(cx=.55,cy=.62,z=1.25,px=-.07,py=.02,pz=0),dict(cx=.62,cy=.30,z=2.1,px=.06,py=0,pz=.3))
@plano
def D07h(t,D):
    k=suave(t/D,.1); im,d,c=mar('v7h',k,t,ss=1); im=rotulo(im,d,c,'DEPÓSITO',(30300,13300,130),900,ease(sm(.45,.62,t/D)),bru=0); return fin(rotulo(im,d,c,'LLEGARON AQUÍ',(21300,18600,420),430,ease(sm(.06,.20,t/D))*sm(.72,.58,t/D)),.6)
@plano
def D07i(t,D): return fin(aire('v7i',suave(t/D,.1)*.92,t,ss=1),.6)
