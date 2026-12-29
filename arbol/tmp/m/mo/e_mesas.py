# e_mesas.py escena ancho spp : naturalezas muertas y mesas del documental (Cycles)
import sys; sys.path.insert(0,'/tmp/m/mo'); from mesa3d import *
E=sys.argv[1]; W_=int(sys.argv[2]) if len(sys.argv)>2 else 640; S_=int(sys.argv[3]) if len(sys.argv)>3 else 16; limpia()
def mesa(esc=.42,**k): caja(30,20,.4,madera(esc=esc,**k),(0,0,-.2),b=.05)
def hierro():
    import real; m=mat('hierro'); real.hierro_viejo(m,1.2); return m
def galleta(loc,r=.55,giro=0,sem=1):
    m=mat('gal%d'%sem,(.46,.30,.15),.85); rugoso(m,9,.6,9,dist=.05); o=pon(torno('g',[(0,0),(r*.96,0),(r,.03),(r*1.01,.09),(r*.97,.145),(r*.9,.16),(0,.17)],64),m,loc,(0,0,giro)); h=mat('hoyo',(.05,.03,.015),.9)
    for i in range(19):
        a=i*2.4; q=r*.80*math.sqrt(i/19); b=pon(torno('h',[(0,.004),(.022,.003),(.024,0)],12),h,(loc[0]+q*math.cos(a),loc[1]+q*math.sin(a),loc[2]+.171))
    return o
def cajacerillas(loc,giro=0,abre=.55,n=6,cab=False):
    e=bpy.data.objects.new('cc',None); bpy.context.collection.objects.link(e); c1=mat('carton',(.33,.20,.10),.85); rugoso(c1,30,.5,8,dist=.01); c2=mat('lija',(.05,.03,.025),.95); rugoso(c2,120,.9,2,dist=.01); c3=mat('azulc',(.07,.12,.17),.8); rugoso(c3,30,.4,8,dist=.01)
    P=[caja(1.5,.92,.03,c3,(0,0,.365),b=.005),caja(1.5,.92,.03,c3,(0,0,.015),b=.005),caja(1.5,.03,.36,c2,(0,-.46,.19),b=.005),caja(1.5,.03,.36,c2,(0,.46,.19),b=.005)]
    P+=[caja(1.46,.84,.02,c1,(abre,0,.045),b=.004),caja(.02,.84,.27,c1,(abre+.73,0,.18),b=.004),caja(1.46,.02,.27,c1,(abre,-.41,.18),b=.004),caja(1.46,.02,.27,c1,(abre,.41,.18),b=.004)]
    et=malla('etq',[(-.70,-.425,.3805),(.70,-.425,.3805),(.70,.425,.3805),(-.70,.425,.3805)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(et,rugoso(mat('etq',rug=.8,img=T+'cerillas.jpg',esp=.25),40,.25,8,dist=.01),suave=False); P.append(et)
    for o in P: o.parent=e
    r=random.Random(3)
    for i in range(n): q=cerilla((abre-.02+r.uniform(-.05,.05),-.30+.6*i/max(1,n-1),.07+.03*(i%2)),(0 if cab else 180)+r.uniform(-4,4),1.15); q.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def martillo(loc,giro=0):
    e=bpy.data.objects.new('m',None); bpy.context.collection.objects.link(e); fe=hierro(); o=pon(torno('mango',[(0,0),(.10,0),(.12,.4),(.095,1.4),(.11,2.6),(.0,2.62)],24),madera('mm',(.12,.06,.03),(.30,.17,.08),2.,eje=(6,6,1)),(0,0,.16),(-90,0,0)); o.parent=e
    for o in (caja(.95,.34,.34,fe,(-.05,2.45,.18),b=.05),caja(.22,.42,.40,fe,(-.50,2.45,.18),b=.04)): o.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def tenazas(loc,giro=0):
    e=bpy.data.objects.new('t',None); bpy.context.collection.objects.link(e); fe=hierro()
    for s in (1,-1):
        for a,b,r in (((0,0),(s*.32,-2.4),.055),((0,0),(-s*.22,.55),.07),((-s*.22,.55),(-s*.02,.95),.06)):
            L=math.hypot(b[0]-a[0],b[1]-a[1]); o=pon(torno('v',[(0,0),(r,0),(r,L),(0,L)],16),fe,(*a,.08+.03*s),(-90,0,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))-90)); o.parent=e
    o=pon(torno('r',[(0,0),(.12,0),(.12,.2),(0,.22)],20),fe,(0,0,0)); o.parent=e; e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def jabon(loc,giro=0): m=mat('jab',(.55,.47,.33),.5); rugoso(m,10,.4,8,(.35,.7),.03); return caja(1.0,.62,.34,m,(loc[0],loc[1],.17+loc[2]),(0,0,giro),.09)
def farol(loc): # lata con mecha
    fe=rugoso(mat('lata',(.32,.31,.29),.4,1.),12,.5,8,(.25,.7),.02); o=pon(torno('la',[(0,0),(.42,0),(.43,.03),(.42,.55),(.44,.57),(.41,.58),(.40,.10),(0,.10)],64),fe,loc); a=mat('aceite',(.05,.03,.01),.05); pon(torno('ac',[(0,.42),(.40,.42)],48),a,loc); m=mat('mecha',(.03,.02,.02),.9); pon(torno('me',[(0,.3),(.04,.3),(.03,.78),(0,.80)],12),m,loc)
    f=mat('llama',(1,.6,.2)); b=f.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.16,1); b.inputs['Emission Strength'].default_value=22; o=pon(torno('fl',[(0,.76),(.05,.80),(.075,.90),(.05,1.06),(.018,1.22),(0,1.30)],20),f,loc); o.visible_shadow=False; return o
def zapato(loc,giro=0,lado=1): # bota baja de cuero hecha a mano: secciones a lo largo
    P=[(-1.05,.30,.75),(-.9,.36,1.0),(-.55,.36,1.02),(-.25,.34,.80),(.05,.36,.60),(.45,.42,.46),(.85,.40,.38),(1.12,.28,.30),(1.24,.10,.18)]; v=[];f=[];n=28
    for x,w,h in P:
        for i in range(n): a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); v.append((x,(abs(c)**.75)*math.copysign(1,c)*w*(1 if s<0 else 1-.35*s)+lado*.05*x*x,(h/2)*(1+(abs(s)**.7)*math.copysign(1,s))+.10))
    for j in range(len(P)-1):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
    f+=[tuple(range(n-1,-1,-1)),tuple((len(P)-1)*n+i for i in range(n))]; m=mat('cz',(.045,.022,.012),.5); rugoso(m,9,.8,9,(.35,.8),.05); o=pon(malla('z',v,f),m,loc,(0,0,giro)); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
    m2=mat('su',(.03,.015,.01),.8); so=[(x,w*1.12) for x,w,_ in P]; v=[(x,s*w+lado*.05*x*x,z) for z in(0,.11) for s,L in((1,so),(-1,so[::-1])) for x,w in L]; k=2*len(so); q=pon(malla('su',v,[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]),m2,loc,(0,0,giro),False); return o
def pizarra(loc,giro=0,esc=1.,img='pizarra.jpg',rot=(0,0)):
    e=bpy.data.objects.new('pi',None); bpy.context.collection.objects.link(e); w,h=2.93*esc,2.*esc; m=mat('piz'+img,rug=.55,img=T+img,esp=.4); o=malla('p',[(-w/2,-h/2,.09),(w/2,-h/2,.09),(w/2,h/2,.09),(-w/2,h/2,.09)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(o,m,suave=False); o.parent=e; ma=madera('mpz',(.09,.05,.025),(.26,.15,.075),2.)
    for sx,sy,x,y in ((w+.3,.17,0,h/2+.05),(w+.3,.17,0,-h/2-.05),(.17,h+.1,w/2+.05,0),(.17,h+.1,-w/2-.05,0)): o=caja(sx,sy,.16,ma,(x,y,.08),b=.03); o.parent=e
    e.location=loc; e.rotation_euler=(math.radians(rot[0]),math.radians(rot[1]),math.radians(giro)); return e
def tabla(loc,giro=0,esc=1.): # duela curvada con el carbón ya escrito
    import cv2; a=cv2.imread(T+'tabla.jpg').astype(np.float32)
    for i in range(5): a*=1-.88*cv2.imread(T+f'carbon{i}.png').astype(np.float32)/255
    cv2.imwrite(T+'tabla_c.jpg',a.astype('u1')); w,h=4.9*esc,1.5*esc; n=40; v=[];uv=[];f=[]
    for i in range(n+1):
        u=i/n; an=h*(1-.18*(2*u-1)**2)
        for j in range(13): q=j/12; v.append(((u-.5)*w,(q-.5)*an,.10+.16*math.sin(math.pi*u)+.10*math.sin(math.pi*q))); uv.append((u,q))
    for i in range(n):
        for j in range(12): a_=i*13+j; f.append((a_,a_+13,a_+14,a_+1))
    m=mat('tb',rug=.8,img=T+'tabla_c.jpg',esp=.25); rugoso(m,20,.3,8,dist=.02); o=pon(malla('tb',v,f,uv),m,loc,(0,0,giro)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.13; return o
def instrumental(loc,giro=0): # estuche con acero: lupa, pinzas, regla; nada más
    e=bpy.data.objects.new('i',None); bpy.context.collection.objects.link(e); te=mat('terc',(.08,.012,.016),.95); rugoso(te,60,.7,4,dist=.01); ac=rugoso(mat('acero2',(.55,.57,.60),.2,1.),10,.05,8,(.12,.35),.01); P=[caja(5.,2.7,.30,madera('mi',(.05,.02,.01),(.14,.06,.03),1.5),(0,0,.15),b=.04),caja(4.7,2.4,.02,te,(0,0,.305),b=.01)]
    for k,(x,L) in enumerate(((-1.7,1.9),(-1.25,1.7),(.95,1.9),(1.4,1.6))):
        for s in ((-.03,.03) if k<2 else (0,)): P.append(pon(torno('q',[(0,0),(.02,.02),(.045,.5),(.06,1.1),(.05,L),(0,L+.02)],16),ac,(x+s*2,-L/2,.38),(-90,0,s*40)))
    la=laton(); P.append(pon(torno('lu',[(.52+.05*math.cos(a),.05*math.sin(a)) for a in np.linspace(0,2*math.pi,14)]),la,(-.1,.38,.40))); P.append(pon(torno('ml',[(0,0),(.06,0),(.07,.6),(.05,1.05),(0,1.06)],20),madera('me2',(.02,.01,.006),(.05,.03,.02),3),(-.1,-1.22,.40),(-90,0,0)))
    for o in P: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def registros(x0,y,z,n,sem=1): # lomos de registros en un estante
    r=random.Random(sem); x=x0
    for i in range(n): g=r.uniform(.42,.78); h=r.uniform(3.0,3.7); c=[(.07,.02,.012),(.03,.04,.03),(.05,.035,.02),(.02,.028,.04)][r.randrange(4)]; e=libro(3.0,h,g,(x+g/2,y,z+h/2),0,c,40+i+sem*20); e.rotation_euler=(math.radians(90),math.radians(r.uniform(-1.5,1.5)),math.radians(90)); e.location=(x,y,z+h/2); x+=g+.02
lj=lampara; R3=(0,0,0)
if E=='h05d': # ración sobre tabla mojada; 19 sombras las pone el montaje
    caja(30,20,.4,madera('tm',(.030,.022,.017),(.11,.085,.065),.30,(.10,.45)),(0,0,-.2),b=.05)
    for x,y in ((-3.,1.8),(2.7,2.4),(3.9,-1.7)): caja(.03,20,.02,mat('ju',(.004,.004,.004)),(x,0,.0))
    for i,(x,y,z) in enumerate(((-1.7,.25,0),(-.75,-.35,0),(-1.35,-.1,.18),(-.55,.75,0),(-1.05,.35,.36))): galleta((x,y,z),.52+.02*(i%3),i*37,i)
    p=mat('cerdo',(.36,.15,.10),.38); rugoso(p,5,.5,9,(.25,.6),.08); caja(1.55,.95,.42,p,(1.25,-.05,.21),(0,0,-14),.13); g=mat('grasa',(.66,.55,.42),.35); rugoso(g,5,.5,8,(.2,.5),.06); caja(1.57,.97,.13,g,(1.25,-.05,.47),(0,0,-14),.06)
    for i in range(60): r=random.Random(i); m=pon(torno('go',[(0,.03),(.03,.028),(.055,.015),(.062,0)],14),bpy.data.materials.get('gota') or mat('gota',(.02,.02,.02),.03,esp=1.),(r.uniform(-5,5),r.uniform(-3,4),0)); m.scale=[r.uniform(.4,1.5)]*2+[.8]
    a=lj((-5.5,3.6),3.,.35,520,(1,.72,.42),(0,0,0)); b=lj((2,9),6,3.5,420,(.45,.62,1.),(0,0,0)); camara((.2,-5.8,3.9),(-.05,.15,.15),46,2.4,(-.6,0,.3)); L=dict(cal=[a],frio=[b])
if E in('h05e',):
    mesa(.5,a=(.03,.017,.01),b=(.09,.05,.028)); cajacerillas((-.4,.3,0),-24,.62,6,True); cerilla((.30,-1.02,0),14); cerilla((-1.75,-.7,0),-52,quem=True); a=lj((1.9,.5),1.5,.12,60,(1,.60,.26),(0,0,.2)); b=lj((-6,5),6,3,150,(.42,.6,1.),(0,0,0)); c=lj((-2.6,-7),3.2,1.6,95,(.50,.66,1.),(0,0,.2)); camara((.5,-4.2,2.3),(0,0,.12),52,1.8,(-.1,0,.3)); L=dict(cal=[a],frio=[b,c])
if E=='h08a': # la mesa llena
    mesa(); martillo((-3.7,-1.9,0),-28); tenazas((-1.7,-1.9,0),32); farol((-.7,1.4,0)); jabon((.75,-1.15,0),18); jabon((.89,-1.06,.0),-11).location.z=.505; libro(1.9,2.6,.38,(3.2,-.2,0),24,(.03,.036,.028),7); libro_abierto('pag043.jpg','pag073.jpg',2.0,(-3.1,1.7,0),9,.4); libro(2.6,3.4,.7,(3.6,3.7,0),14,sem=3); cajacerillas((.7,.55,0),30,.3); papel('gra017.jpg',3.3,(.9,3.4,0),-6,.06,.3,6); catalejo((-6.0,3.9,.33),20); brujula((-1.9,-.25,.0),.42,20)
    a=lj((-.7,1.4),1.5,.10,85,(1,.62,.30),(0,-2,0)); a.data.type='POINT'; c=lj((-5,-1),5,.6,330,(1,.72,.45),(0,0,0)); b=lj((5,8),7,3,300,(.42,.6,1.),(0,0,0)); camara((.1,-7.4,4.9),(.0,.35,.1),42,3.2,(0,-.4,.3)); L=dict(llama=[a],cal=[c],frio=[b])
if E=='h08g': # la otra: una caja de cerillas
    mesa(.42,a=(.035,.022,.014),b=(.10,.062,.036)); cajacerillas((.0,-.1,0),18,.35,4); a=lj((-5,2.5),4.,.4,300,(1,.72,.45),(0,0,0)); b=lj((5,8),7,3,260,(.42,.6,1.),(0,0,0)); camara((.1,-7.4,4.9),(0,.35,.1),42,3.2,(0,-.1,.2)); L=dict(cal=[a],frio=[b])
if E in('h10g','h11g'):
    mesa(); papel('mapa.jpg',9.8,(-.35,.2,0),-90,.04,.2,3,120,dobl=(('x',.338,-.04),('x',.618,.04)))
    if E=='h10g': pizarra((1.80,.42,.10),-11,.80)
    pluma((-3.6,-1.6,.1),30); brujula((-4.9,1.9,0),.6,30); a=lj((-4.6,3.2),3.6,.35,360,(1,.74,.48),(0,.5,0)); b=lj((3.5,-5),6,2,150,(.42,.6,1.),(0,0,0)); camara((.7,-5.6,4.2),(.7,.35,0),46,2.6,(.6,.3,.1)); L=dict(cal=[a],frio=[b])
if E=='h11b': # el caso se entierra bajo páginas
    mesa(); r=random.Random(5)
    for i,p in enumerate(('pag187','pag089','pag130','pag190','pag133','pag073','pag187','pag110','pag144','pag190','pag187')): papel(p+'.jpg',3.3,(r.uniform(-2.7,2.7) if i<9 else (.9 if i==9 else -.35),r.uniform(-1.3,2.6) if i<9 else (.5 if i==9 else .15),.10*i),r.uniform(-35,35) if i<10 else -5,.06,.35,i)
    libro(2.5,3.5,.6,(-5.,3.5,0),-20,sem=4); libro(2.6,3.6,.8,(4.9,3.6,0),12,(.03,.036,.028),5); a=lj((-4,3.5),4.,.4,400,(1,.74,.48),(0,0,0)); b=lj((4,-6),6,2,150,(.42,.6,1.),(0,0,0)); camara((-.2,-5.6,5.0),(-.1,.2,.4),42,3.2,(-.3,0,.6)); L=dict(cal=[a],frio=[b])
if E=='h11f':
    mesa(); instrumental((-1.6,.2,0),7); pizarra((2.6,.35,0),-12,.95); libro(2.4,3.3,.5,(3.9,4.2,0),16,sem=6); papel('pag190.jpg',2.6,(-5.1,2.8,0),20,.05,.35,7); a=lj((-4.5,3.8),3.6,.35,380,(1,.76,.52),(0,0,0)); b=lj((4.5,-4),6,2.4,230,(.42,.6,1.),(0,0,0)); camara((.3,-6.5,4.3),(.35,.1,.1),43,2.6,(.0,-.1,.3)); L=dict(cal=[a],frio=[b])
if E=='h13g':
    ma=madera('es',(.045,.022,.012),(.12,.06,.03),.6)
    for z in (0,4.2): caja(24,3.6,.18,ma,(0,0,z-.09),b=.03)
    caja(24,.1,9,mat('f',(.01,.008,.006),.9),(0,1.8,4)); registros(-9.5,-.1,0,30,1); registros(-9.5,-.1,4.2,30,2); caja(.16,3.6,9,ma,(3.4,0,4),b=.03); caja(24,8,.2,madera('es2',(.03,.016,.01),(.08,.045,.025),.6),(0,-5.8,-1.2),b=.03); libro_abierto('pag190.jpg','pag187.jpg',2.1,(.6,-4.7,-1.1),-6,.5)
    a=lj((-4.5,-5.5),3.4,.35,620,(1,.72,.45),(.5,-1,1)); b=lj((7,-8),6,2.4,300,(.42,.6,1.),(0,0,1.5)); camara((-.6,-10.6,3.1),(.15,0,1.35),40,2.8,(0,-1.6,1.5)); L=dict(cal=[a],frio=[b])
if E[:4]=='h14a': # mesa del final: a todo · b sin bote · c sin pizarra · d solo la cruz
    n='abcd'.index(E[4]) if len(E)>4 else 0; mesa(); papel('mapa.jpg',9.6,(0,.2,0),-90,.04,.2,3,120,dobl=(('x',.338,-.04),('x',.618,.04)))
    if n<1: papel('gra038.jpg',3.9,(-3.5,-.15,.34),14,.05,.3,9)
    if n<2: pizarra((2.9,1.55,.10),-15,.85)
    if n<3: tabla((.9,-1.55,.06),-7,.95)
    if n<3: papel('pag130.jpg',2.4,(-4.9,2.7,.05),18,.05,.4,12); cajacerillas((4.6,-1.3,0),40,.3); brujula((-4.3,-1.9,0),.5,10)
    a=lj((-4.4,3.4),4.,.4,430,(1,.75,.50),(0,.4,0)); b=lj((4,-6),7,2.4,220,(.42,.6,1.),(0,0,0)); camara((.0,-6.4,5.4),(.0,.30,0),41,3.4,(0,0,.1)); L=dict(cal=[a],frio=[b])
if E=='h10e': # choza en ruinas: tablones, puerta vencida, hierba que entra; sin nadie
    r=random.Random(6); mw=madera('ta',(.020,.017,.014),(.085,.072,.058),.5,(.6,.95),eje=(7,7,.7)); x=-7
    while x<7:
        w=r.uniform(.42,.72); al=r.uniform(5.2,6.4) if not -3.2<x<-1.8 else r.uniform(2.4,4.2)
        if not (.1<x+w/2<2.5): caja(w,.13,al,mw,(x+w/2,3.+r.uniform(-.05,.05),al/2-.2),(r.uniform(-1,1),r.uniform(-1.6,1.6),0),b=.02)
        x+=w+r.choice((.03,.05,.09,.16,.03))
    for z in (1.2,4.3): caja(14,.16,.26,mw,(0,2.85,z),(0,0,0),b=.02)
    for i in range(4): caja(.56,.12,4.7,mw,(.42+.60*i-.1,2.2-.33*i,2.0),(24,15,-16),b=.02)
    for i in range(6): caja(13,.5,.12,mw,(0,2.9-1.0*i-.4,6.3+.10*i),(4,r.uniform(-2,2),0),b=.02) if i not in (2,) else None
    su=mat('tierra',(.040,.032,.024),.95); rugoso(su,1.6,1.,10,dist=.35); caja(30,24,.2,su,(0,0,-.1)); caja(5.2,.34,.12,mw,(-2.6,.2,.10),(0,0,22)); caja(3.6,.40,.12,mw,(3.0,.6,.08),(0,0,-38)); caja(.7,.7,.62,mw,(-4.3,1.8,.3),(0,0,12))
    hi=mat('hierba',(.10,.12,.045),.8); v=[];f=[]
    for i in range(5200):
        a=r.random(); px,py=(r.gauss(1.3,1.0),r.uniform(1.0,6)) if a<.55 else ((r.choice((-1,1))*r.uniform(3.5,6.8),r.uniform(1.,2.9)) if a<.8 else (r.uniform(-7,7),r.uniform(3.4,8)))
        h=r.uniform(.35,1.25)*(1 if py<3 else 1.5); an=r.uniform(0,6.28); le=r.uniform(.1,.6)*h; dx,dy=math.cos(an),math.sin(an); w=.018; k=len(v); v+=[(px-dy*w,py+dx*w,0),(px+dy*w,py-dx*w,0),(px+dx*le*.35-dy*w*.8,py+dy*le*.35+dx*w*.8,h*.6),(px+dx*le*.35+dy*w*.8,py+dy*le*.35-dx*w*.8,h*.6),(px+dx*le,py+dy*le,h)]; f+=[(k,k+1,k+3,k+2),(k+2,k+3,k+4)]
    pon(malla('hi',v,f),hi,suave=False)
    a=lj((2.4,13),5.5,1.2,5200,(.86,.93,1.),(0,1.5,.8)); a2=lj((-9,12),8,1.6,3000,(.80,.90,1.),(-1,2,1)); b=lj((0,-9),5,4,190,(.55,.68,.95),(0,2,2)); fo=caja(60,.1,30,mat('cielo',(.4,.45,.5)),(0,26,8)); fo.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.50,.58,.66,1); fo.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55
    camara((-.7,-7.8,2.3),(.35,2.6,2.35),31,4.,(0,2.5,2)); L=dict(sol=[a,a2],frio=[b])
saca(E,L,W_,W_*9//16,S_)
