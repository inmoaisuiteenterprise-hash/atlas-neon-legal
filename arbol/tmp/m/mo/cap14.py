from cap08 import *
from cap08 import _c
P={}
def plano(f): P[f.__name__]=f; return f
MA=dict(cx=.50,cy=.48,z=1.06,px=.09,py=0,pz=0,rol=.012); MB=dict(cx=.47,cy=.42,z=1.42,px=-.09,py=0,pz=.25,rol=-.008)
def me14(l,k,f=1.): return M3('h14a'+l,dict(cal=1.05*f,frio=.85),k,MA,MB)
@plano
def H14a(t,D): return me14('a',.10*t/D,fuerza(t*.4))
@plano
def H14b(t,D): # los indicios se van retirando con el paso de una sombra
    k=.10+.90*suave(t/D,.05); f=fuerza(t*.4); T_=[1.1,3.6,6.5]; i=sum(t>a+1.1 for a in T_); a=me14('abcd'[i],k,f)
    if i<3 and t>T_[i]: x=mz(-.35,1.35,ease((t-T_[i])/1.1)) if i%2==0 else mz(1.35,-.35,ease((t-T_[i])/1.1)); s=1 if i%2==0 else -1; b=me14('abcd'[i+1],k,f); X=XX/W+(YY/H-.5)*.16; q=sm(-.04,.04,(x-X)*s)[...,None]; a=(a*(1-q)+b*q)*(1-.80*np.exp(-((X-x)/.15)**2))[...,None]
    return a
vuelo('h14c',[(0,25700,30300,470,22600,28200,430),(1,24900,29400,520,22450,28050,440)],32,(300,11),dict(niebla=.55,techo=400,nubes=.7,bruma=1/16000))
vuelo('h14d',[(0,24900,29400,520,22450,28050,440),(1,24300,29000,560,22400,28000,440)],32,(296,17),dict(niebla=.25,techo=380,nubes=.62,bruma=1/26000,luz=2.2))
from jiron import jiron
def _DC():
    from mira import TL
    return (TL['H14c']['z']-TL['H14c']['a'])/30
@plano
def H14c(t,D): # una nube se engancha en la roca y parece humo
    k=suave(t/D,.1); im,d,c=aire('h14c',k,t,prof=True,gr=dict(sat=.7,exp=.95)); x,y,z=pantalla(c,(22700,28250,430)); im=jiron(im,x+10,y+24,t*30); return fin(im,.9)
@plano
def H14d(t,D): # la nube se va: queda la hierba al sol
    k=suave(t/D,.1); im,d,c=aire('h14d',k,t,prof=True,gr=dict(sat=.8,exp=.98)); x,y,z=pantalla(c,(22700,28250,430)); im=jiron(im,x+10,y+24,(t+_DC())*30,op=.95*(1-sm(1.6,2.9,t))); return fin(im,.9)
@plano
def H14e(t,D): # por el humo y por un nombre, alguien salió a buscar; dejaron víveres
    if t<3.6: k=suave(t/3.6,.1); return M3('h10g',dict(cal=1.05*fuerza(t*.4),frio=.9),k,dict(cx=.42,cy=.34,z=1.80,px=.08,pz=.3,rol=.01),dict(cx=.56,cy=.42,z=1.14,px=-.08,pz=.0,rol=-.01))
    if t<7.5: k=suave((t-3.6)/3.9,.1); im,o=G('c047',[(0,.62,.55,1.10,-.08,0,0),(1,.40,.50,1.50,.08,0,.3)],k,.4,.5,.65,.48,1.,(.58,.66,.74),(1.05,.88,.64)); return im
    k=suave((t-7.5)/(D-7.5),.1); im,o=F('f002',[(0,.50,.55,1.08,.014,0,0),(1,.44,.62,1.42,-.014,0,.05)],k,.5,1.2,.86,tin=(1.08,1.,.86)); return fin(im,.9)
@plano
def H14f(t,D): # refugios y postes que señalan el camino
    if t<3.2: k=suave(t/3.2,.1); im,o=F('f055',[(0,.58,.40,1.70,-.03,0,.06),(1,.46,.50,1.10,.035,0,0)],k,.5,1.2,.86,tin=(1.07,1.,.87)); return fin(im,.9)
    k=suave((t-3.2)/(D-3.2),.1); im,o=G('c020',[(0,.50,.36,1.05,.012,0,0),(1,.46,.325,1.55,-.012,0,.04)],k,.5,.35,.6,.50,1.,(.56,.66,.78),(1.08,.88,.62)); return im
vuelo('h14g',[(0,20800,46200,230,15900,44300,40),(1,17300,45300,140,14300,43900,60)],48,(300,16),dict(luz=1.6,nubes=.7,bruma=1/16000,olas=1.1))
vuelo('h14g2',[(0,15200,44700,120,18000,43000,120),(1,16100,44300,900,24500,38500,250)],52,(75,9),dict(luz=1.8,amb=.44,nubes=.5,bruma=1/26000,cb=(.50,.42,.36)))
@plano
def H14g(t,D): # la misma cala, cuarenta años después
    if t<4.4: k=suave(t/4.4,.1); return fin(aire('h14g',k,t,gr=dict(sat=.6,exp=.94)),.9)
    if t<8.2: k=suave((t-4.4)/3.8,.1); im,o=F('f053',[(0,.56,.42,1.10,.035,0,0),(1,.39,.60,1.42,-.035,0,.10)],k,.5,1.2,.84); return fin(bruma(im,o,t,.35),.9)
    if t<13.7: 
        k=suave((t-8.2)/5.5,.08); im,o=F('f002',[(0,.62,.40,1.55,-.014,.0,.05),(1,.47,.50,1.10,.014,0,0)],k,.5,1.2,mz(.62,.92,sm(8.6,11.5,t)),tin=(1.12,1.,.80)); u,v=up(o.u.astype(f32)),up(o.v.astype(f32)); im=im+(np.exp(-((u-.42)/.16)**2-((v-.62)/.24)**2)*sm(9.4,11.6,t)*.24)[...,None]*np.array([1.,.62,.26],f32); return fin(im,.9)
    k=suave((t-13.7)/(D-13.7),.1); return fin(aire('h14g2',k,t,gr=dict(sat=.7,exp=1.02,tin=(1.09,1.,.88))),.9)
vuelo('h14h',[(0,30500,33500,520,23500,28500,420),(.30,28900,33300,760,22600,28300,420),(1,28200,36800,2100,21000,28800,100)],46,[(0,292,9.),(1,286,4.5)],dict(luz=1.9,amb=.42,nubes=.55,bruma=1/26000,cb=(.52,.40,.33),niebla=.7,techo=300))
@plano
def H14h(t,D): # atardecer real, y de vuelta al papel: la cruz
    if t<9.6:
        k=suave(t/12.,.1); im=fin(aire('h14h',k,t,gr=dict(sat=.75,exp=1.02,tin=(1.12,1.,.84))),.9)
        if t<8.2: return im
    k=suave((t-8.2)/6.5,.06); f=fuerza(t*.35); b=M3('h11g',dict(cal=1.05*f,frio=.75),k,dict(cx=.52,cy=.50,z=1.16,px=.08,py=0,pz=0,rol=.012),dict(cx=.40,cy=.34,z=1.50,px=-.08,py=0,pz=.30,rol=-.006))
    if t<9.6: a=ease((t-8.2)/1.4); return im*(1-a)+b*a
    if t>12.5: # el expediente se cierra: el viaje del comienzo, al revés; después, sello, farol y humo (final.py)
        import toma,final; de=toma.vuelta((239-round((t-12.5)*30))/30) if t<16.6-1e-6 else final.cierre(t,D); a=ease(min(1,(t-12.5)/1.1)); b=b*(1-a)+de*a if a<1 else de
    return b*sm(D+.02,D-1.25,t)
