from cap08 import *
from cap08 import _c
P={}
def plano(f): P[f.__name__]=f; return f
CAL=((.52,.62,.72),(1.05,.84,.60))
@plano
def H09a(t,D): # el astillero en invierno; botan el bote reformado
    if t<4.6: k=suave(t/4.6,.1); im,o=G('c041',[(0,.70,.55,1.45,-.09,0,.2),(1,.42,.48,1.10,.09,0,0)],k,.45,.45,.6,.42,.95,(.54,.66,.80)); return fin(nieve(im,t,260,8,.5,170))
    k=suave((t-4.6)/(D-4.6),.1); im,o=G('c042',[(0,.36,.62,1.45,.10,0,0),(1,.52,.46,1.08,-.09,0,.25)],k,.48,.45,.6,.42,1.,*CAL); return im
@plano
def H09b(t,D): # se van tres, se quedan dos
    k=ease(t/D); im,o=G('c043',[(0,.34,.60,1.65,.045,0,.1),(1,.66,.41,1.62,-.045,0,.1)],k,mz(.45,.52,k),.45,.42,.34,1.1,*CAL); return im
@plano
def H09c(t,D): # el libro de Raynal, ordenado y limpio
    if 'r' not in _c: _c['r']=ME.foto(cv2.imread(D_+'tex/gra042.jpg'),2600,mar=300,relieve=.5)
    m,cj=_c['r']; q=ruta([(0,900,1050,math.log(1500),50,16),(1,1600,1150,math.log(2100),38,-4)]); k=suave(t/D,.12); return fin(ME.pinta(m,q(k),q(min(1,k+.008)),[(mz(700,1700,k),500,460,1300,1.75)],ambiente=.6,coc_=22),.7)
@plano
def H09d(t,D): # el diario suena distinto: los demás no quieren zarpar
    if t<4.4: k=suave(t/4.4,.12); return lee('110',[(0,.34,.10,1500,40,-16),(1,.55,.16,1250,30,3)],k,t,[(mz(.1,.65,k),.02,300,900,1.9)],am=.30)
    if t<7.3: u=t-4.4; im=Clip('oscar4',.5)(u); return fin(lluvia(grada(zoom(im,1.78+.08*u/3,.02,.62,.012*math.sin(t*1.6),0,14*math.sin(t*1.9)),.45,1.25,.78),t,.28,.4),.95)
    k=suave((t-7.3)/(D-7.3),.1); im,o=G('c043',[(0,.70,.44,1.5,-.08,0,.0),(1,.74,.40,1.95,.08,0,.3)],k,.52,.40,.45,.36,1.,(.44,.55,.68),(.92,.80,.64)); return fin(lluvia(im,t,.22,.4))
@plano
def H09e(t,D): # dos frases del diario, una contra otra
    k=suave(t/D,.12); s=ease((t-2.0)/.9); return lee('110',[(0,.50,.395,1250,26,-3),(1,.50,.455,1080,22,2)],k,t,[(.42,mz(.33,.42,s),250,mz(420,360,s),2.1)],am=.07,vi=1.)
SOL=[((1.10,.78,.58),.70,.62),((.80,.88,1.04),.62,.5),((1.16,.70,.46),.66,.7),((.72,.82,1.0),.50,.45),((1.12,.92,.70),.86,.6)]
def _astro(r,c,s,i): # el disco nítido se funde en su propio resplandor; con nubes gruesas solo queda la claridad
    x,y,z=[float(np.dot(c[3+3*q:6+3*q],s)) for q in range(3)]
    if z<=0: return r
    px,py=c[13]+c[12]*x/z,c[14]-c[12]*y/z
    if not(-300<px<W+300 and -300<py<H+300): return r
    d=np.sqrt((XX-px)**2+(YY-py)**2); m=np.clip((52-d)/18,0,1)[...,None]; an=((d>44)&(d<62)); q=r[an].mean(0) if an.any() else r.mean((0,1)); r=r*(1-m)+q*m # fuera el disco recortado
    f=(1.,.42,1.,0.,.95)[i]; col=np.array(((1.,.93,.80),(.93,.97,1.),(1.,.86,.64),(1,1,1),(1.,.93,.78))[i],f32)
    g=f*(.95*np.exp(-(d/(24 if i!=1 else 40))**2)+.42*np.exp(-(d/62)**2)+.22*np.exp(-(d/170)**2)+.10*np.exp(-(d/420)**2)); return 1-(1-np.clip(r,0,1))*(1-np.clip(g,0,1)[...,None]*col)
DIAS=[(296,5,12,(296,12,.6),2.0,.38,.6,(.50,.43,.38),(1.04,1.,.95),.80),(290,7,10,(288,8,.9),1.3,.46,.9,(.36,.41,.46),(.95,1.,1.06),.86),(305,3,9,(304,8,.3),2.0,.32,.3,(.56,.40,.30),(1.06,.99,.90),.78),(304,16,19,(304,20,.9),.9,.44,.9,(.30,.35,.40),(.93,1.,1.07),.86),(300,6,14,(304,16,.7),2.2,.40,.7,(.55,.46,.36),(1.06,1.,.90),.84)]
@plano
def H09f(t,D): # cinco amaneceres en mar abierto y el golpe de mar
    if t<4.75:
        def dia(i,u): # mar abierto desde la altura del bote: cinco luces distintas, el sol sube deprisa y la cubierta cabecea
            import isla; az,e0,e1,sc,lu,am,nu,cb,tin,ex=DIAS[i]; T=t+37*i; h=4.6+1.5*math.sin(t*1.9+i)+.5*math.sin(t*3.3); pit=-34-30*math.sin(t*1.9+i+.9); a=math.radians(300+4*math.sin(t*.7)); x,y=300-2.4*t+900*i,-9000-1.4*t
            c=cam((x,y,h),(x+1000*math.sin(a),y-1000*math.cos(a),h+pit),54,.045*math.sin(t*1.45+.4)); k=mz(e0,e1,ease(u/.95)*.5+u/1.9)
            r=isla.pinta(c,sol(az,k),ss=2,luz=lu,amb=am,nubes=nu,olas=1.9,bruma=1/16000,cb=cb,t=T,lejos=40000,sc=sc); r=isla.tono(r,exp=ex,sat=.85,gam=1.25,tinte=tin); r=_astro(r,c,sol(az,k),i); return lluvia(r,t,.30,.34) if i==3 else r
        i=min(4,int(t/.95)); u=t-i*.95; im=dia(i,u)
        if i>0 and u<.20: im=mezcla(dia(i-1,.95+u),im,ease(u/.20))
        return fin(im,.95)
    k=suave((t-4.75)/(D-4.75),.08); im,o=G('c044',[(0,.45,.46,1.24,.09,.02,0),(1,.64,.62,1.55,-.11,-.03,.45,.05)],k,.6,.6,.6,.45,1.); return fin(lluvia(im,t,.25,.5))
@plano
def H09g(t,D): # llegan: primera luz cálida
    k=suave(t/D,.1); im,o=G('c045',[(0,.48,.66,1.0,.08,0,0),(1,.43,.50,1.16,-.08,0,.3)],k,.42,.45,.62,.50,1.05,(.72,.70,.66),(1.12,.88,.60)); return im
vuelo('h09h',[(0,29900,29900,34,22800,28300,300),(1,29560,29860,38,22600,28250,330)],lambda k:mz(34,15,ease(k)),(300,14),dict(niebla=lambda k:.9,techo=360,nubes=.8,bruma=1/17000,olas=1.5))
@plano
def H09h(t,D): # el Flying Scud, y otra vez la ladera desde su cubierta
    if t<3.1: k=suave(t/3.1,.1); im,o=G('c047',[(0,.30,.50,1.7,.09,0,0,.02),(1,.24,.48,2.15,-.07,0,.25,-.02)],k,.45,.5,.6,.45,.95,(.58,.68,.78),(1.,.86,.66)); return im
    k=(t-3.1)/(D-3.1); s=VU['h09h'](k,t); c=s[0]; im=aire('h09h',k,t); im=zoom(im,1.06,.5,.5,.016*math.sin(t*1.5),0,20*math.sin(t*1.9)); return fin(im,.9)
