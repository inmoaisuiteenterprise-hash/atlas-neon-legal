# dun4.py: buscar la caseta; la isla equivocada
from dunlib import *
NIE=dict(luz=1.6,amb=.8,nubes=.9,olas=1.3,sc=(304,24,.9),bruma=1/9000)
g_=lambda x,y,h: (x,y,alt(x,y)+h)
vuelo('v4a',[(0,*g_(13150,18500,9),13500,18250,alt(13150,18500)+2),(1,*g_(13185,18476,8),13540,18230,alt(13185,18476)+4)],50,(304,24),NIE,dict(sat=.45,exp=1.1))
vuelo('v4c',[(0,*g_(12880,18560,8),13250,18420,alt(12880,18560)+4),(1,*g_(12925,18545,7),13300,18400,alt(12925,18545)+5)],50,(304,24),NIE,dict(sat=.45,exp=1.1))
vuelo('v4d',[(0,*g_(12900,18420,26),14200,18200,alt(12900,18420)-30),(1,*g_(12960,18410,30),15800,18000,alt(12960,18410)-40)],50,(304,24),dict(luz=2.1,nubes=.7,olas=1.2,sc=(304,24,.7),bruma=1/45000),dict(exp=1.05))
vuelo('v4e',[(0,13600,18150,300,17000,17700,200),(.5,14400,18050,150,18000,17600,190),(1,15000,17950,95,18500,17500,260)],46,(304,24),dict(luz=2.2,nubes=.7,olas=1.4,sc=(304,24,.7),bruma=1/45000),dict(exp=1.05))
vuelo('v4f',[(0,12750,22500,1500,12750,18400,60),(1,13500,21900,1250,12800,18400,60)],36,(304,30),dict(luz=2.1,amb=1.0,nubes=.3,olas=1.2,bruma=1/40000),dict(exp=1.05))
vuelo('v4g',[(0,14250,19800,330,14650,16500,40),(1,14450,19700,290,14700,16500,50)],52,(304,24),dict(luz=2.2,amb=1.3,nubes=.7,olas=1.4,sc=(304,24,.7),bruma=1/45000),dict(exp=1.05))
vuelo('v4i',[(0,10700,20400,430,12800,18450,130),(1,11700,21000,470,12900,18450,130)],40,(304,24),dict(luz=2.1,amb=1.0,nubes=.6,olas=1.4,bruma=1/45000),dict(exp=1.05))
@plano
def D04a(t,D):
    im,d,c=mar('v4a',suave(t/D,.1),t,ss=1); return fin(nieb(im,d,t,.55,10,330),.7)
@plano
def D04b(t,D): # el depósito: la luz de la puerta entra y descubre lo que hay
    k=suave(t/D,.1); a=ease(sm(.05,.6,t/D)); o=mesa3('caseta',dict(sol=2.1*a,relleno=mz(.6,3.0,a)),**{q:mz(A,B,k) for q,A,B in (('cx',.40,.56),('cy',.55,.47),('z',1.45,1.12),('px',-.10,.08),('py',.02,0),('pz',.25,0.))}); return fin(o.im,.8)
@plano
def D04c(t,D):
    def A(t,T): im=cli('v150_0',t,1.,sat=.25,exp=.95,z=1.50+.05*t/T,cx=.05,cy=.55); return fin(im,.7)
    def B(t,T): im,d,c=mar('v4c',suave(t/T,.1),t,ss=1); return fin(nieb(im,d,t,.42,8,420),.7)
    return dos(t,D,.45,A,B,.5)
@plano
def D04d(t,D):
    k=suave(t/D,.1); im,d,c=mar('v4d',k,t,ss=1); q=.95*(1-sm(.12,.85,t/D)); return fin(nieb(im,d,t,q,15,mz(520,9000,sm(.05,.85,t/D))),.6)
@plano
def D04e(t,D): return fin(aire('v4e',suave(t/D,.1),t),.6)
@plano
def D04f(t,D):
    def A(t,T): im,o=F_('isla',[(0,.36,.42,1.05,-.07,0,0),(1,.44,.44,1.35,.07,0,.15)],suave(t/T,.1)); return im
    def B(t,T): k=suave(t/T,.1); im,d,c=mar('v4f',k,t); a=ease(sm(.10,.45,t/T)); return fin(rotulo(im,d,c,'DISAPPOINTMENT',(12800,17000,120),235,a),.6)
    return dos(t,D,.36,A,B,.6)
@plano
def D04g(t,D): k=suave(t/D,.1); im,d,c=mar('v4g',k,t); a=ease(sm(.12,.40,t/D)); return fin(rotulo(im,d,c,'6,5 KM',(15050,17300,30),330,a),.6)
@plano
def D04h(t,D): # la luz se queda en un nombre y se va apagando
    k=suave(t/D,.1); q=1-.72*ease(sm(.45,1.,t/D)); A=dict(cx=.31,cy=.34,z=2.4,px=.04,py=.0,pz=.1); B=dict(cx=.285,cy=.31,z=2.8,px=-.03,py=0,pz=.25); o=mesa3('roca_a',dict(luz=2.2*q,frio=1.9),**{x:mz(A[x],B[x],k) for x in A}); return fin(lluvia(o.im,t,.12,.12),.9)
@plano
def D04i(t,D): return fin(aves(aire('v4i',suave(t/D,.1),t,ss=1),t,12,8,.55,.30,.7,.45,.012),.6)
