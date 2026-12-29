# dun1.py: bloque 1, el bote que llega
from dunlib import *
MAN=dict(luz=2.2,nubes=.7,olas=1.45,bruma=1/26000,sc=(328,12,.7)); CL=dict(exp=1.12)
vuelo('v1a',[(0,13614,17428,10,13732,17228,4),(1,13622,17416,8,13730,17230,5)],11,(330,13),MAN,CL)
vuelo('v1b',[(0,13640,17395,7,13732,17252,5),(1,13645,17386,6,13731,17255,5)],8.5,(330,13),MAN,CL)
vuelo('v1e',[(0,13672,17338,2.6,13706,17288,2.6),(1,13678,17334,2.0,13702,17290,2.4)],15,(330,13),{**MAN,'olas':1.6},CL)
vuelo('v1f',[(0,13620,17430,14,13700,17230,6),(.4,13560,17520,120,13560,16800,60),(1,13500,17600,300,12800,14500,150)],50,(330,13),MAN,CL)
vuelo('v1g',[(0,13868,18228,alt(13880,18225)+48,17000,17300,185),(1,13985,18200,alt(13880,18225)+40,17200,17500,185)],36,(330,16),{**MAN,'luz':2.3,'niebla':lambda k:1.25*(1-sm(.05,.75,k)),'techo':420,'bruma':1/40000,'olas':1.2},dict(exp=1.0))
def b1(t): return 13736-1.3*t,17240+3.2*t
@plano
def D01a(t,D): k=suave(t/D,.1); im,d,c=mar('v1a',k,t); x,y=b1(t); import dun11; im=aves(bote_en(im,d,c,x+2.0-.7*t,y,t,'proa',exp=1.45,bru=.04),t,7,5,.25,.22,.6,.8,.015); im=im*(np.array([.80,.91,1.08],f32)*(1-(s_:=np.clip(YY/900,0,1)[...,None]))+np.array([.97,1.,1.03],f32)*s_); return fin(dun11.orilla(im,k,t,186,70,925,mv=80)*1.25,.6) # desde el primer fotograma: once hombres en la orilla y un bote que llega
@plano
def D01b(t,D): k=suave(t/D,.1); T=t+5; im,d,c=mar('v1b',k,T); x,y=b1(T-1); return fin(bote_en(im,d,c,x,y,T,'proa',exp=.55,bru=.03),.7)
@plano
def D01c(t,D): k=suave(t/D,.12); im,o=F_('grupo',[(0,.44,.58,1.75,-.10,.02,0),(.5,.50,.52,2.0,.0,0,.15),(1,.60,.44,2.35,.10,-.02,.3)],k); return im
@plano
def D01d(t,D): k=suave(t/D,.12); im,o=F_('bote',[(0,.42,.62,1.25,-.10,.03,0),(.55,.50,.74,2.0,.03,0,.35),(1,.55,.76,2.9,.14,-.02,.6)],k); return im
@plano
def D01e(t,D): k=suave(t/D,.12); T=t+20; im,d,c=mar('v1e',k,T); return fin(bote_en(im,d,c,13700+.7*t,17291-.5*t,T*1.25,'lado',exp=1.15,s=1.),.7)
@plano
def D01f(t,D): k=suave(t/D,.15); T=t+27; im,d,c=mar('v1f',k,T); return fin(bote_en(im,d,c,13702,17232,T,'popa',exp=1.1,bru=.05),.7)
@plano
def D01g(t,D): k=suave(t/D,.15); im=aire('v1g',k,t+4); return fin(im,.7)
