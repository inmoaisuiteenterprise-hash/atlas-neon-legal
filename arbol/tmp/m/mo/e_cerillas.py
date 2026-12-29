# seis cerillas sobre la lona húmeda; c6: enteras, c2: cuatro gastadas y dos enteras, cd: dos en su lata
from kit import *; from kit import _nodo; limpia(); q=os.environ.get('VAR','c6'); r=random.Random(4)
LO=lona('l',((.15,.125,.095),(.29,.25,.19),(.43,.38,.30)),hilo=1300.,bump=.6)
g=lambda x,y:.05*ru(x*.7,y*.7,2)+.020*math.sin(x*1.3+y*2.2)+.03*math.exp(-((y-.95-.1*x)/.10)**2)
tela(lambda u,w:(-3+6*u,-1.8+4.6*w,g(-3+6*u,-1.8+4.6*w)),300,240,LO,gr=0)
MF=noisemat('palo',((.20,.125,.065),(.42,.29,.165),(.60,.45,.28)),(.28,.5,.74),3.,(.6,.9),.6,.004,estira=(.6,14.,14.)); FO=noisemat('fosforo',((.085,.012,.008),(.21,.030,.018),(.36,.075,.045)),(.3,.5,.72),14.,(.55,.95),1.,.02,esp=.4)
CB=noisemat('carbon',((.006,.006,.006),(.022,.020,.019),(.10,.095,.09)),(.3,.55,.8),14.,(.7,1.),1.,.02); 
def quemada(): # el palo se va ennegreciendo hacia la cabeza
    m=noisemat('pq',((.20,.125,.065),(.42,.29,.165),(.60,.45,.28)),(.28,.5,.74),3.,(.6,.9),.6,.004,estira=(.6,14.,14.)); L=m.node_tree.links; b=m.node_tree.nodes['Principled BSDF']; c=b.inputs['Base Color'].links[0].from_socket; co=_nodo(m,'ShaderNodeTexCoord'); se=_nodo(m,'ShaderNodeSeparateXYZ'); L.new(co.outputs['Object'],se.inputs[0]); k=_nodo(m,'ShaderNodeMapRange'); k.inputs['From Min'].default_value=-.06; k.inputs['From Max'].default_value=.12; L.new(se.outputs['X'],k.inputs[0]); mi=_nodo(m,'ShaderNodeMixRGB'); L.new(k.outputs[0],mi.inputs[0]); L.new(c,mi.inputs[1]); mi.inputs[2].default_value=(.012,.010,.009,1); L.new(mi.outputs[0],b.inputs['Base Color']); return m
PQ=quemada()
def cer(x,y,gi,gast=False,z=None,L=.98):
    e=bpy.data.objects.new('ce',None); bpy.context.collection.objects.link(e); s=int(x*100)+7; n=26; v=[];f=[]; w=.030
    for i in range(n+1): # palo cuadrado, astillado; el gastado se dobla
        t=i/n; X=(t-.5)*L; dz=(.10*max(0,t-.62)**1.5*2.2 if gast else 0)+.004*ru(t*3,s); dy=(.03*max(0,t-.6)**1.5*3*math.sin(s) if gast else 0)+.004*ru(t*3,s+9.); k=w*(1-(.35*max(0,t-.55)/.45 if gast else 0))
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)): v.append((X,dy+a*k*(1+.06*ru(X*9,a,b+s)),.032+dz+b*k*(1+.06*ru(X*9,a+5,b+s))))
    for i in range(n):
        for j in range(4): f.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
    f+=[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]; o=bisel(pon(malla('palo',v,f),PQ if gast else MF,suave=False),.005,2); o.parent=e
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.056); o=bpy.context.object
    for p in o.data.vertices: c=p.co.normalized(); p.co=p.co*(1+(.20 if gast else .07)*ru(c.x*1.7+s,c.y*1.7,c.z*1.7,3)); p.co.x*=1.55 if not gast else 1.0
    tz=.10*.38**1.5*2.2 if gast else 0; pon(o,CB if gast else FO,(L/2-.005,.03*.4**1.5*3*math.sin(s) if gast else 0,.032+tz)); o.parent=e
    e.location=(x,y,(g(x,y) if z is None else z)+.004); e.rotation_euler=(0,0,math.radians(gi)); return e
if q in('c6','c2'):
    for i in range(6): cer(-.05+.03*math.sin(i*2.),-.62+.245*i,3*math.sin(i*1.7+1),q=='c2' and i<4)
else:
    la=noisemat('lata',((.06,.035,.022),(.17,.14,.12),(.34,.32,.30)),(.3,.5,.7),5.,(.28,.65),.35,.006); la.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.85
    def caj(x0,x1,y0,y1,z0,h,t=.022):
        for a in ((x1-x0,y1-y0,t,(x0+x1)/2,(y0+y1)/2,z0+t/2),(x1-x0,t,h,(x0+x1)/2,y0,z0+h/2),(x1-x0,t,h,(x0+x1)/2,y1,z0+h/2),(t,y1-y0,h,x0,(y0+y1)/2,z0+h/2),(t,y1-y0,h,x1,(y0+y1)/2,z0+h/2)): caja(a[0],a[1],a[2],la,a[3:],b=.008)
    caj(-.72,.72,-.36,.36,.04,.24); tela(lambda u,w:(-.70+1.4*u,-.34+.68*w,.075+.018*ru(u*5,w*4)+.012*math.sin(u*17)),70,40,lona('l2',((.10,.06,.045),(.20,.11,.08),(.30,.18,.13)),hilo=300.),gr=0); cer(-.02,-.08,4,z=.085); cer(.03,.10,-3,z=.085)
    o=caja(1.46,.74,.03,la,(0,.52,.36),(62,0,0),b=.01)
W=mat('agua',(1,1,1),.02); W.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1; W.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.33
for i in range(150): # gotas
    x,y=r.uniform(-1.5,1.5),r.uniform(-1.1,1.3); s=r.uniform(.006,.030)*(1 if r.random()<.35 else .5); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=s); o=bpy.context.object; o.scale=(1.1,1,.62); pon(o,W,(x,y,g(x,y)+s*.2)); o.visible_shadow=False
luz=[foco((1.9,2.1,1.0),(0,0,0),30,(1.,.80,.56),.20)]; cielo=[foco((-1.8,-.6,2.8),(0,0,0),42,(.60,.77,1.),1.2)]
camara((.35,-1.95,1.35),(.06,-.02,.02),44,f=6.3,foco=(.2,-.10,.05))
dispara('cer_'+q,dict(luz=luz,cielo=cielo))
