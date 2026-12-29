"""escenas.py: escenas fijas en Cycles, con cada luz por separado. VAR=nombre python3 escenas.py  (PV=.4 para vista previa)"""
import sys,os; sys.path.insert(0,'/mnt/project-files/voynich/codigo/motor'); from cosas3d import *
V=os.environ['VAR']; limpia(); TXV='/tmp/voy/tx/'
FRIA=lambda x=2.5,y=2.6,z=3.,e=30,r=1.5:foco((x,y,z),(0,0,0),e,(.45,.62,1.),r)
def cinco(x0=-1.25,dx=.62,y=.35): return [candela((x0+dx*i,y+.14*math.sin(i*2.1),0),.62-.09*((i*3)%5)/2,.062,True,26.) for i in range(5)]
if V=='cerrado': mesa_(); cerrado((-.30,-.62,0),16,.21); v=candela((-.92,.62,0),.42,en=40); camara((.35,-2.9,1.55),(.02,.08,.18),50,f=5.6,foco=(.1,-.6,.2)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V=='entreabre': # se abre solo unos milímetros, con luz dentro
    mesa_(); e=cerrado((-.55,-.45,0),4,.20,abre=9); d=punto((.75,-.42,.235),3.2,(1.,.16,.06),.05); d2=punto((.40,-.1,.235),2.2,(1.,.16,.06),.05); camara((1.55,-1.75,.42),(.10,-.25,.17),62,f=4.,foco=(.55,-.75,.2)); v=candela((-1.1,.9,0),.42,en=34); fuera(V,dict(vela=[v],frio=[FRIA(e=40)],dentro=[d,d2]))
if V=='abierto': mesa_(); abierto((0,-.1,0),-6,os.environ.get('IZ','193'),os.environ.get('DE','194')); v=candela((-1.30,.80,0),.42,en=48); camara((.45,-2.65,1.85),(.0,.10,.12),46,f=5.6,foco=(.2,-.3,.12)); fuera(os.environ.get('NOM',V),dict(vela=[v],frio=[FRIA()]))
if V=='cinco': # cinco velas sobre las páginas, cada una con su luz
    mesa_(); abierto((0,-.55,0),2,'193','194'); L=cinco(); camara((.0,-2.6,1.05),(.0,.10,.30),40,f=5.6,foco=(0,.2,.4)); fuera(V,{**{'v%d'%i:[l] for i,l in enumerate(L)},'frio':[FRIA(e=26)]})
if V in('carta','cartan'): # la mesa de Marci: vela casi gastada, pluma y carta
    mesa_(); lamina(TXV+'carta1665_l.png',1.15,(.05,-.25,.0),-5,.008,.05,2); V=='carta' and pluma_ave((.30,-.42,.03),(1.05,.35,.95),1.35,1); tintero((.95,.20,0)); v=candela((-.78,.30,0),.12,.085,True,38.); camara((.10,-2.15,1.35),(.06,-.08,.10),46,f=5.,foco=(.2,-.4,.05)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V in('sobre1','sobre2'):
    mesa_(); sobre((-.30 if V=='sobre2' else 0,-.15,0),-8,1.1,.70,1); 
    if V=='sobre2': sobre((.62,.18,.0),13,1.0,.60,2,m=papel_mat('s2',(.50,.47,.41)))
    v=candela((-1.05,.65,0),.40,en=38); camara((.12,-1.85,1.15),(.06,-.02,.06),46,f=4.5,foco=(0,-.15,.05)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V=='cajon': # el sobre dentro de un cajón
    N2=madera('nog',(.020,.009,.005),(.085,.038,.018),.9,(.3,.6),(1.,9.,1.)); caja(3.2,2.2,.08,N2,(0,0,-.04),b=.01); caja(3.2,.08,.62,N2,(0,-1.1,.24),b=.02); caja(3.2,.08,.62,N2,(0,1.1,.24),b=.02); caja(.08,2.2,.62,N2,(-1.6,0,.24),b=.02); caja(.08,2.2,.62,N2,(1.6,0,.24),b=.02); caja(5,.5,1.4,N2,(0,1.5,.5),b=.03)
    lamina(TXV+'carta1665.png',.9,(-.62,.15,.004),24,.01,.06,5); sobre((.10,-.10,.03),-9,1.1,.70,1); r=random.Random(3); 
    pon(torno('llave',[(0,0),(.02,0),(.02,.36),(0,.36)]),laton(),(.95,.35,.03),(90,0,40)); l=foco((-1.2,-1.8,2.2),(0,0,0),120,(1.,.62,.30),.22); camara((.15,-2.15,1.85),(.04,-.02,.05),46,f=5.6,foco=(0,-.1,.08)); fuera(V,dict(vela=[l],frio=[FRIA(e=50)]))
if V=='lupa': mesa_(); abierto((-.45,-.15,0),3,'193',os.environ.get('DE','194'),.10,.12); lupa((.12,-.28,0),.30,-38,.27,4); v=candela((-1.35,.75,0),.42,en=46); camara((.30,-1.55,1.45),(.16,-.24,.18),50,f=5.,foco=(.12,-.28,.14)); fuera(V,dict(vela=[v],frio=[FRIA(e=36)]))
if V=='dados':
    mesa_(); lamina(PGD+'194.jpg',1.25,(-.10,-.10,0),7,.010,.05,3); dado((.28,-.42,.02),.11,24,(5,3,6)); dado((.52,-.28,.02),.11,-37,(2,6,4)); dado((.40,-.62,.02),.11,68,(4,1,5))
    for i,(x,y,g) in enumerate(((.78,.10,22),(.70,.20,3),(.60,.27,-14))): lamina(TXV+'naipe%d.png'%i,.34,(x,y,.012+.012*(2-i)),g,.003,.03,i+4,.5)
    v=candela((-1.05,.60,0),.40,en=38); camara((.40,-1.70,.95),(.34,-.18,.05),50,f=4.,foco=(.36,-.45,.08)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V=='plumas': # cinco plumas sobre una misma hoja
    mesa_(); lamina(PGD+'194.jpg',2.1,(0,-.10,0),0,.010,.05,3)
    for i in range(5): x=-.86+.43*i; pluma_ave((x,-.55+.05*math.sin(i*2),.03),(x+.50,.35,.95+.1*math.sin(i)),1.25,i+1)
    v=candela((-1.35,.80,0),.42,en=52); camara((.05,-3.0,1.15),(.12,.0,.24),42,f=4.5,foco=(0,-.5,.1)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V=='objetos': # lo que cada uno dejó sin terminar
    mesa_(); lamina(TXV+'carta1665.png',.85,(-.72,-.22,.0),11,.008,.05,2); lamina(TXV+'retrato.png',.52,(-.02,.10,.0),-7,.005,.03,4); lupa((.52,-.38,0),.20,-30,.055,0); sobre((.98,.12,0),-12,.72,.46,2); v=candela((-.30,.85,0),.34,en=40); camara((.10,-2.35,1.55),(.10,-.02,.08),46,f=6.,foco=(.1,-.2,.05)); fuera(V,dict(vela=[v],frio=[FRIA()]))
if V=='estante': # un lomo sin título entre otros
    N2=madera('nog',(.018,.008,.004),(.070,.030,.014),.9,(.3,.6),(1.,9.,1.)); caja(6,1.2,.10,N2,(0,.35,-.05),b=.01); caja(6,1.2,.10,N2,(0,.35,1.72),b=.01); caja(6,.1,2.2,N2,(0,.95,.8),b=.01); r=random.Random(5); x=-2.6
    while x<2.6:
        g=r.uniform(.14,.30); hh=r.uniform(1.15,1.52)
        if abs(x-(-.10))<.16 and x<.05: # el nuestro: claro, blando, sin nada escrito
            o=caja(.24,.95,1.34,vitela('nu'),(x+.13,.33,.67),(0,2.5,0),b=.05); x+=.30; continue
        c=r.choice(((.045,.016,.009),(.03,.02,.013),(.05,.03,.015),(.022,.018,.017),(.055,.012,.010))); cu=mat('cu%d'%int(x*1000),c,.5); rugoso(cu,46,.4,10,(.38,.75),.010); caja(g,.95,hh,cu,(x+g/2,.36+r.uniform(0,.04),hh/2),b=.035)
        for q in (.16,.34,.66,.84): caja(g*1.04,.03,.022,cu,(x+g/2,-.128+r.uniform(0,.004),hh*q),b=.008)
        x+=g+.006
    v=foco((-1.3,-2.0,1.75),(0,0,.7),105,(1.,.55,.24),.10); camara((.42,-2.35,.92),(.03,.0,.76),50,f=3.2,foco=(.03,-.12,.7)); fuera(V,dict(vela=[v],frio=[FRIA(-2.5,-2.4,3.2,26)]))
if V=='rejilla': # cartulina con tres huecos sobre una tabla de sílabas
    mesa_(); lamina(TXV+'tabla.png',1.7,(0,-.1,0),2,.004,.02,3); m=papel_mat('cart',(.36,.25,.13)); w,h=.95,.42; H3=[(-.30,.05),(-.02,-.06),(.26,.03)]; hw,hh=.095,.052; v=[];f=[]
    xs=sorted({-w/2,w/2}|{x+s*hw for x,_ in H3 for s in(-1,1)}); ys=sorted({-h/2,h/2}|{y+s*hh for _,y in H3 for s in(-1,1)}); nx=len(xs)
    v=[(x,y,0) for y in ys for x in xs]; f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(len(ys)-1) for i in range(nx-1) if not any(abs((xs[i]+xs[i+1])/2-x)<hw and abs((ys[j]+ys[j+1])/2-y)<hh for x,y in H3)]
    o=pon(malla('rej',v,f),m,(.06,-.14,.040),(0,0,2),False); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.010; v_=candela((-1.0,.62,0),.40,en=38); camara((.12,-1.75,1.25),(.05,-.10,.03),50,f=6.,foco=(.05,-.14,.04)); fuera(V,dict(vela=[v_],frio=[FRIA()]))

def losa(img,x,y,g,h=2.6): # página enorme, de pie, como una puerta
    o=lamina(img,h/1.45,(0,0,0),0,.010,.0,int(x*7)+20,.9); w=h/1.45; e=padre((x,y,h/2-.02),g); o.parent=e; o.rotation_euler=(math.radians(90),0,0); return e
if V=='puertas': # tres páginas de pie en la oscuridad, entreabiertas, con luz detrás
    su=mat('su',(.020,.017,.016),.35); rugoso(su,9,.35,8,(.12,.5),.01); caja(40,40,.2,su,(0,8,-.1),b=.01); ne=mat('ne',(.004,.004,.005),.9); G={}
    for i,(x,g,im) in enumerate(((-2.3,40,'194'),(0,-38,'64'),(2.3,-44,'205'))):
        losa(PGD+im+'.jpg',x,3.2+(.35 if i==1 else 0),g); y=3.2+(.35 if i==1 else 0)
        for s_ in (-1,1): caja(.10,.22,2.8,ne,(x+s_*.98,y+.15,1.4),b=.01)
        caja(2.06,.22,.12,ne,(x,y+.15,2.78),b=.01); l=foco((x+(.5 if g<0 else -.5),y+1.7,1.5),(x,y-1.4,.6),150,(1.,.20,.07) if i==2 else (1.,.50,.20),.5); G['p%d'%i]=[l]
    caja(40,.2,12,ne,(0,6.5,5),b=.01); fr=foco((0,-3.,5.5),(0,3.2,1.2),260,(.45,.62,1.),1.5); lu=foco((-.6,-2.6,.6),(0,3.2,1.2),90,(1.,.55,.24),.15); camara((.0,-4.9,1.15),(0,3.2,1.30),40,f=8,foco=(0,3.2,1.3)); fuera(V,{**G,'frio':[fr],'vela':[lu]})
if V=='monedas': # seiscientos ducados
    mesa_(); r=random.Random(6); oro=mat('oro',(.62,.36,.08),.30,1.); rugoso(oro,34,.5,8,(.18,.5),.004)
    def mon(x,y,z,g=0,rx=0,ry=0):
        R_=.105; o=pon(torno('mo',[(0,.006),(R_*.30,.0075),(R_*.34,.005),(R_*.62,.0055),(R_*.70,.008),(R_*.76,.0055),(R_*.90,.0055),(R_*.94,.010),(R_,.009),(R_,-.009),(R_*.94,-.010),(0,-.006)],72),oro,(x,y,z)); o.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(g)); return o
    for (x,y,n) in ((-.55,.35,17),(-.30,.55,24),(-.02,.40,13),(.26,.60,28),(.52,.38,19),(.80,.58,10),(-.82,.60,8),(.02,.80,31),(.55,.85,22)):
        for k in range(n): mon(x+r.gauss(0,.006),y+r.gauss(0,.006),.010+.0205*k,r.uniform(0,360))
    for k in range(46): mon(r.gauss(.05,.52),r.uniform(-.75,.12),.012+(.02*(k%3)),r.uniform(0,360),r.uniform(-9,9),r.uniform(-9,9))
    v=candela((-1.05,.25,0),.42,en=40); camara((.35,-2.0,.95),(.02,.10,.16),48,f=4.,foco=(.0,-.05,.05)); fuera(V,dict(vela=[v],frio=[FRIA(e=40)]))
if V=='claustro': # galería de arcos a oscuras, con luna
    pi=noisemat('pie',((.05,.047,.043),(.12,.112,.10),(.19,.178,.16)),(.3,.5,.72),1.6,(.75,.95),.5,.02,esc2=18.); su=noisemat('sue',((.035,.033,.032),(.08,.075,.07),(.12,.112,.105)),(.3,.5,.7),1.2,(.18,.6),.35,.01); caja(12,60,.2,su,(0,20,-.1),b=.01)
    def arco(x,y,eje): # pilar + arco apuntado, en planta x,y
        for z0,z1,w_ in ((0,.28,.62),(.28,.42,.52),(.42,2.3,.36),(2.3,2.48,.50),(2.48,2.62,.60)): caja(w_,w_,z1-z0,pi,(x,y,(z0+z1)/2),b=.03)
    n=11; P_=2.5
    for i in range(n+1): arco(-1.8,i*P_,0); arco(1.8,i*P_,0)
    def costilla(a,b,z0,al,g=.22): # nervio curvo entre dos puntos
        m=26; q=[(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m,z0+al*(1-abs(2*k/m-1)**2.1)**.62) for k in range(m+1)]; pon(tubo(q,g/2,10,'cos'),pi)
    for i in range(n):
        for x in (-1.8,1.8): costilla((x,i*P_),(x,(i+1)*P_),2.6,1.15,.34)
        costilla((-1.8,i*P_),(1.8,i*P_),2.6,1.5,.34); costilla((-1.8,i*P_),(1.8,(i+1)*P_),2.6,1.62,.20); costilla((1.8,i*P_),(-1.8,(i+1)*P_),2.6,1.62,.20)
    caja(8,60,.3,pi,(0,20,4.45),b=.01); caja(.3,60,5,pi,(2.35,20,2.2),b=.01); caja(.3,60,.8,pi,(-1.95,20,.4),b=.03); caja(4,.3,5,pi,(0,28.5,2.2),b=.01)
    for i in range(n): caja(.3,P_*1.02,1.6,pi,(-2.0,(i+.5)*P_,4.2),b=.01)
    lu=foco((-13,3,9.5),(1.2,11,.6),9000,(.50,.68,1.),.5); lj=foco((0,27.6,1.3),(0,20,1.),70,(1.,.42,.14),.12); camara((.45,-1.6,1.55),(-.15,12,1.75),30,f=11,foco=(0,8,1.5)); fuera(V,dict(luna=[lu],vela=[lj]))
if V=='aguja': # pliegos sueltos, aguja e hilo rojo por el pliegue
    mesa_(); r=random.Random(4)
    for i,(im,x,y,g) in enumerate((('146',-.62,.42,17),('141',.72,.38,-13),('63',-.35,-.02,5))): lamina(PGD+im+'.jpg',1.05,(x,y,.004+.012*i),g,.010,.02,i+3)
    lamina(PGD+'64.jpg',1.12,(.24,-.16,.070),-4,.012,.03,9); ro=mat('hilo',(.34,.010,.008),.75); rugoso(ro,300,.6,3,None,.001); ac=mat('acero',(.62,.60,.56),.22,1.); Q=[]
    for k in range(9): y=-.78+.15*k; x=-.235-.010*k; z=.098; Q+=[(x+.004,y,z+.012),(x-.004,y+.05,z+.014),(x,y+.075,z-.01),(x,y+.11,z-.012)]
    L=[Vector(q) for q in Q]; a=L[-1]; b=Vector((.34,.10,.22)); L+=[a.lerp(b,t)+Vector((.05*math.sin(t*7),.04*math.sin(t*5),.10*math.sin(t*3.1))) for t in (.1,.22,.34,.46,.58,.70,.82,.92)]+[b]
    F=[]
    for i in range(len(L)-1):
        p=[L[max(i-1,0)],L[i],L[i+1],L[min(i+2,len(L)-1)]]
        for k in range(7): t=k/7; F.append(tuple(.5*((2*p[1])+(p[2]-p[0])*t+(2*p[0]-5*p[1]+4*p[2]-p[3])*t*t+(-p[0]+3*p[1]-3*p[2]+p[3])*t**3)))
    pon(tubo(F,.0065,8,'hilo'),ro); d=Vector((.62,-.42,.30)).normalized(); d2=Vector((-.70,-.55,-.36)).normalized(); pon(tubo([tuple(b+Vector((0,0,.0))+d2*(.62*t)) for t in np.linspace(-.03,1,30)],lambda u:.0125*(1-u**5)+.0006,10,'agu'),ac)
    v=candela((-1.2,.62,0),.42,en=46); camara((.40,-1.95,1.15),(.02,-.08,.09),50,f=4.,foco=(.0,-.25,.12)); fuera(V,dict(vela=[v],frio=[FRIA(e=40)]))
if V=='vitrina': # torre de libros detrás de un cristal, a oscuras
    r=random.Random(8); me=mat('met',(.03,.026,.022),.4,.8); su=mat('suv',(.03,.028,.027),.16); caja(40,30,.2,su,(0,6,-.1),b=.01); N=9; al=.62
    CU=[mat('cv%d'%i,c,.55) for i,c in enumerate(((.10,.035,.018),(.06,.035,.02),(.13,.09,.045),(.05,.045,.042),(.16,.12,.07),(.08,.02,.016),(.22,.17,.10)))]; [rugoso(c,30,.3,6,(.4,.75),.006) for c in CU]; LL=[]
    for p in range(N):
        z=p*al+.12; caja(7.4,.9,.035,me,(0,4,z-.03),b=.005)
        for c in range(6):
            x=-3.6+c*1.2; caja(.03,.9,al,me,(x,4,z+al/2-.03),b=.004); u=x+.04
            while u<x+1.13: g=r.uniform(.035,.10); h=r.uniform(.34,.52); u+g<x+1.17 and caja(g,.34+r.uniform(0,.1),h,r.choice(CU),(u+g/2,3.86+r.uniform(-.02,.02),z+h/2-.01),(0,r.uniform(-1.2,1.2),0),b=.008); u+=g+.004
        LL.append(foco((0,2.9,z+al-.08),(0,4,z+.1),30,(1.,.62,.30),1.6))
    caja(.03,.9,N*al,me,(3.6,4,N*al/2),b=.004); vi=mat('vid',(.9,.95,1.),.03); b=vi.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.12; caja(9,.03,9,vi,(0,2.4,4),b=.005)
    for i in range(7): caja(.06,.10,9,me,(-4.2+1.4*i,2.36,4),b=.01)
    caja(.9,.6,.95,me,(.95,.35,.475),b=.02); q=abierto((.95,.35,1.0),18,'193','194'); q.scale=(.30,.30,.30); q.rotation_euler[0]=math.radians(14); fo=foco((.95,-.2,3.6),(.95,.35,1.),46,(1.,.80,.55),.12); camara((-.55,-4.2,1.25),(.25,2.6,1.95),30,f=5.,foco=(.95,.35,1.)); fuera(V,dict(torre=LL,foco=[fo],frio=[foco((-5,-4,5),(0,3,2),120,(.45,.62,1.),2.)]))
