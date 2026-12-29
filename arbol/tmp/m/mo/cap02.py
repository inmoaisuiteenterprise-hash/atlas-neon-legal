from util import *; import mesa as ME
from fuego import humo,enaire
from espumar import espuma
from cap05 import pantalla
P={}
def plano(f): P[f.__name__]=f; return f
vuelo('h02a',[(0,40600,31200,1750,35600,30700,0),(.55,38000,30700,1250,33800,30200,0),(1,33000,29300,420,24500,28000,200)],50,(305,16),dict(modo=4,bri_l=0,niebla=.35,techo=260,olas=1.5,nubes=.8,bruma=1/26000))
@functools.lru_cache(2)
def _lt(txts,cx,cy,al,ancho): # letras sobre la rejilla de la isla (10 m), tumbadas para leerse mirando al oeste
    from isla import base10 as base
    h=base()[0]; o=np.zeros(h.shape,np.uint8); W_,H_=int(ancho/10),int(al*len(txts)*1.15/10); im=Image.new('L',(W_*4,H_*4)); d=ImageDraw.Draw(im)
    for i,x in enumerate(txts):
        t=40; f=ft(ND,t)
        while f.getlength(x)<W_*4*.96 and f.getbbox('D')[3]-f.getbbox('D')[1]<H_*4/len(txts)*.80: t+=4; f=ft(ND,t)
        d.text((W_*2,(i+.5)*H_*4/len(txts)),x,255,f,'mm')
    a=np.asarray(im.resize((W_,H_),Image.LANCZOS)); a=np.rot90(a,1) # arriba del texto = oeste
    y,x=int(cy/10-a.shape[0]/2),int(cx/10-a.shape[1]/2); o[y:y+a.shape[0],x:x+a.shape[1]]=a; return np.ascontiguousarray(o)
from jiron import jiron
@plano
def H02a(t,D): # la fecha es espuma: una ola la forma y otra la rompe
    im,_,c=aire('h02a',suave(t/D,.12),t,prof=True,bri_l=0,modo=0); return fin(espuma(im,c,t,('23 DE AGOSTO','DE 1865'),35050,30680,2300,2950,.4,1.7,3.5,5.2),.7)
@plano
def H02b(t,D): k=suave(t/D,.2); return fin(mesa3('h02b',dict(izq=1.-.35*k,der=.2+.75*k,frio=.8),.5+.02*k,.52-.03*k,1.05+.16*k,.13-.26*k,.03-.05*k,.10*k,rol=-.02+.04*k).im)
def cubierta(t,k,so=(300,14),nb=.75,ex={}): # ladera vista desde un barco que se balancea
    r=.045*math.sin(t*1.15); b=60*math.sin(t*1.15+.8); c=cam((30600-900*k,28120,62+b*.12),(22900,28300,330+b*2.2),17,r); return c,sol(*so)
@plano
def H02c(t,D):
    c,s=cubierta(t,t/D*.5); im=pinta(c,s,W=1920,H=1080,ss=1,**{**B,'t':t*3+20,'niebla':.30,'techo':420,'olas':1.7,'bruma':1/15000,'nubes':.85}); im=halo(grada(tono(im,**TO),.95,1.18,1.,som=(.0,.008,.018),tin=(1.03,1.,.95)),.7,30,.5); return fin(im,.8)
_c={}
@plano
def H02d(t,D): # la frase del diario, con la lámpara y el subrayado al ritmo de la voz
    if 'd' not in _c: _c['d']=ME.foto(cv2.imread(D_+'lib/130.jpg'),2600,mar=300,relieve=.6)
    m,caja=_c['d']; e=mz; k=t/D; q=ruta([(0,1750,1560,math.log(2100),38,-10),(.50,2200,1755,math.log(1500),50,-3),(.60,2150,1765,math.log(1470),50,-2),(1,1130,1850,math.log(1150),55,3)]); c,cb=q(k),q(min(1,k+1/30/D)); return ME.pinta(m,c,cb,[(1350+500*k,1150,300,950,1.7)],[((x0,x1,y),float(sm(a,b,t))) for x0,x1,y,a,b in RAY],ambiente=.7,coc_=26)
D_=D; RAY=[(1722,2811,1778,1.5,2.9),(700,935,1880,3.35,3.9)]
def catalejo_(im,cx,cy,r,bl=2.): # boca del catalejo
    q=np.sqrt((XX-cx)**2+(YY-cy)**2); m=1-sm(r-7*bl,r+7*bl,q); an=np.exp(-((q-r*1.012)/(r*.016))**2)*.30*np.clip(.6-(XX-cx+YY-cy)/(2.4*r),0,1); return im*(m*(1-.45*(q/r)**4))[...,None]+an[...,None]*np.array([.9,.62,.28],f32)+np.array([.010,.014,.020],f32)*(1-m)[...,None]
@plano
def H02e(t,D): # tres miradas por el catalejo recorren la ladera; la última baja
    i=0 if t<1.7 else 1 if t<3.2 else 2; u=t-(0,1.7,3.2)[i]; g=[[(0,22300,27300,430),(1,22900,28500,420)],[(0,23500,29000,300),(1,22500,27900,470)],[(0,22700,28100,430),(.5,22700,28200,415),(1,23700,28500,-420)]][i]; K=S(*g); m=K(min(1,u/((1.7,1.5,D-3.2)[i]))); s=sacude(t,1,i); c=cam((30300,28120,70),(m[0]+30*s,m[1]+55*sacude(t*1.2,1,3),m[2]+22*s),(7.5,6.,8.5)[i],.03*s); im,d_=pinta(c,sol(300,14),W=1920,H=1080,ss=2,prof=True,**{**B,'t':t*3+30,'niebla':.22,'techo':330,'olas':1.7,'bruma':1/30000,'nubes':.85,'luz':1.9,'sc':(300,14,.8)}); im=halo(grada(tono(im,**TO),.9,1.2,1.12,som=(.0,.008,.018),tin=(1.03,1.,.95)),.7,30,.5); xh,yh,_=pantalla(c,(22650,28200,455)); im=jiron(im,xh,yh+8,t*26+30,e=(.80,.95,.66)[i],op=(.86,.95,.70)[i],luz=(.93,.92,.89),som=(.60,.61,.62)); r=(520,500,540)[i]; return u8(catalejo_(im,960+18*s+(-90,110,0)[i],540+14*sacude(t*.9,1,5),r))/255
@plano
def H02f(t,D): # la hierba real de las islas, subiendo a ras de suelo
    k=suave(t/D,.1); o=gr('f050',[(0,.44,.66,1.75,.10,-.14,.0),(1,.52,.44,1.30,-.09,.10,.75)],k); im=foto(o,.45,1.22,.62); im=bruma(im,o,t+3,.85,(.56,.60,.62),(90,-8),2.8,.45); return fin(im)
@plano
def H02g(t,D): # grabado del regreso: del barco al bote y del bote al hombre que levanta los brazos
    k=suave(t/D,.18); o=gr('c047',[(0,.36,.50,1.52,.10,0,0),(.45,.45,.54,1.40,.0,.02,.1),(1,.55,.56,1.22,-.10,.02,.30)],k); im=grabado(o)*luz(o,.42+.22*k,.42,.62,.34,1.0); im=bruma(im,o,t,.45,(.50,.55,.58),(60,-4),2.6,.35); return fin(im)
@plano
def H02h(t,D): # de noche, la frase del diario se proyecta sobre la montaña
    if 'h' not in _c: im_=Image.new('L',(2200,1000)); d=ImageDraw.Draw(im_); f=ft('NewsreaderDisplay-Italic.ttf',164); [d.text((1100,300+200*i),x,255,f,'mm') for i,x in enumerate(('«Si aquello era humo,','tuvo que haber otros desdichados','en la isla.»'))]; _c['h']=np.asarray(im_,f32)/255
    k=suave(t/D,.1); c=cam((28300-1700*k,30500-560*k,330),(22700,28250,560),24,.02*math.sin(t*.7)); im,d=pinta(c,sol(60,26),W=1920,H=1080,ss=2,prof=True,**{**B,'t':t*2,'niebla':.8,'techo':330,'noche':.72,'luz':.85,'amb':.42,'nubes':.7,'cb':(.20,.27,.38),'bruma':1/20000,'sc':(60,26,.7)}); im=grada(tono(im,**TO),.5,1.2,1.35,som=(.0,.008,.02),tin=(.96,1.,1.07))
    M=_c['h']; n=np.arange(M.shape[1],dtype=f32)[None]/M.shape[1]; q=M.copy(); [q.__setitem__(slice(y0,y1),q[y0:y1]*sm(0,.12,(t-t0)/dd-n[0]*.9+.1)) for y0,y1,t0,dd in ((0,400,2.4,1.1),(400,600,3.2,1.5),(600,1000,4.3,1.0))]; return fin(enaire(im,d,c,q,(22700,28250,770),1560,1-sm(D-.35,D+.1,t),t=t),.9)
@functools.lru_cache(1)
def _haz(): m=np.zeros((1000,2200),f32); cv2.ellipse(m,(1100,500),(960,400),0,0,360,1,-1); return cv2.GaussianBlur(m,(0,0),70)
vuelo('h02i',[(0,15000,55500,7400,20500,33000,0),(1,18500,52000,6400,22500,27000,0)],52,[(0,78,4.),(1,72,13.)],dict(luz=lambda k:1.1+1.7*k,amb=lambda k:.34+.18*k,nubes=.5,bruma=1/42000,cb=(.40,.36,.34)))
@plano
def H02i(t,D): # amanece: las nubes que tapaban el norte se abren
    k=suave(t/D,.1); im,d,c=aire('h02i',k,t,prof=True); X,Y,Z=mundo(d,c); n=cv2.remap(ruido(1024,4,31),np.mod(X/26+t*3,1024).astype(f32),np.mod(Y/26+t*2,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); fr=mz(26000,2500,ease(t/(D-.8))); a=sm(fr+5500,fr-3500,Y+(n-.5)*9000)*(d[::2,::2]<55000)*sm(.18,.5,n+.16); a=cv2.resize(cv2.GaussianBlur(a.astype(f32),(0,0),2),(W,H)); lz=np.array([.86,.78,.70],f32)*(.62+.30*k); return fin(im*(1-.93*a[...,None])+lz*(.93*a*(.72+.5*cv2.resize(n,(W,H))))[...,None],.8)
