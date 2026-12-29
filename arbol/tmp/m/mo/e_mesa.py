# piedra plana: ramas, hilo, lona y agujas hechas con huesos de ala. Un hueco en el centro
from kit import *; limpia(); r=random.Random(8); mp=os.environ.get('VAR','a')
R=roca('piedra'); f=lambda x,y:.035*ru(x*.9,y*.9,3)+.012*ru(x*4,y*4)+.004*ru(x*16,y*16)
terreno(f,-3.2,3.2,-2.2,3.4,320,R); C=corteza(); HU=hueso(); LO=lona('l',((.13,.108,.080),(.27,.232,.178),(.40,.355,.28)),hilo=700.,bump=.4); H=noisemat('hilo',((.32,.27,.19),(.58,.51,.39),(.72,.65,.52)),(.3,.5,.7),40.,(.7,.9),.6,.002)
o=tela(lambda u,w:(-2.6+1.7*u+.1*w,.2+1.9*w,.05+f(-2.6+1.7*u,.2+1.9*w)+.09*abs(ru(u*3,w*3,1))*2+.05*math.sin(u*14+w*5)*(1-w*.4)+.25*math.exp(-((u-.95)/.12)**2)*0),130,130,LO,gr=.012)
for i in range(7): rama((.5+.12*i,1.5+.12*i,.08+.03*(i%3)),(2.6+.1*r.random(),.9+.18*i,.10+.05*(i%2)),.035+.02*r.random(),C,.10,i*5,0,2)
def aguja(x,y,g,L=.34,rota=0,z=None):
    e=bpy.data.objects.new('ag',None); bpy.context.collection.objects.link(e); L2=L*(rota or 1); P=[(t*L2-L/2,.012*math.sin(t*2.6),0) for t in np.linspace(0,1,22)]
    q=pon(tubo(P,lambda u:.0088*(1-(u*L2/L)**3.2)**.8*(1+.10*math.exp(-((u*L2/L-.08)/.07)**2))+.0008,14,'aguja',.10,x),HU); q.parent=e
    bpy.ops.mesh.primitive_cylinder_add(radius=.0034,depth=.08); c=bpy.context.object; c.location=(-L/2+.028,.002,0); c.parent=e; c.hide_render=True; b=q.modifiers.new('o','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'; e.location=(x,y,(z if z is not None else f(x,y)+.016)); e.rotation_euler=(0,0,math.radians(g)); return e
def ala(x,y,g,L=.62,q=1.): # hueso largo de ala, con sus dos cabezas
    P=[(t*L-L/2,.03*math.sin(t*3.1),0) for t in np.linspace(0,1,30)]; o=pon(tubo(P,lambda u:q*(.020+.016*math.exp(-(u/.07)**2)+.019*math.exp(-((1-u)/.06)**2)),16,'ala',.28,x*3),HU); o.location=(x,y,f(x,y)+.032*q); o.rotation_euler=(0,0,math.radians(g))
for x,y,g,L in ((-.25,.95,12,.66),(-.10,1.12,-8,.60),(.18,1.02,25,.52)): ala(x,y,g,L)
if mp=='a':
    aguja(.02,.0,18); aguja(-.42,.22,64,.30); 
else: # agujas rotas, amontonadas
    for i in range(34): a=r.uniform(0,6.28); d=.20*math.sqrt(r.random()); aguja(.25+d*math.cos(a),.05+.7*d*math.sin(a),r.uniform(0,360),.32,r.uniform(.30,.75),f(.25,.05)+.014+.0065*(i//4)+.01*(1-d/.2))
    aguja(-.35,-.02,22)
def ovillo(x,y,q=.17): # ovillo de hilo
    a=np.linspace(0,1,1500); th=a*2*math.pi*62; ph=np.arccos(np.cos(a*2*math.pi*9.3)*.96); P=[(x+q*math.sin(p)*math.cos(t),y+q*math.sin(p)*math.sin(t),f(x,y)+q*.93+q*math.cos(p)*.95) for p,t in zip(ph,th)]; pon(tubo(P,.0062,5,'ov',.1),H); bpy.ops.mesh.primitive_uv_sphere_add(radius=q*.96,location=(x,y,f(x,y)+q*.93)); pon(bpy.context.object,H,(x,y,f(x,y)+q*.93))
ovillo(-.75,.62); P=[(-.60+.55*t+.05*math.sin(t*9),.50-.42*t+.10*math.sin(t*6),0) for t in np.linspace(0,1,70)]; pon(tubo([(x,y,f(x,y)+.008) for x,y,_ in P],.0055,6,'hebra',.1),H)
al=noisemat('alambre',((.05,.025,.015),(.14,.08,.05),(.28,.24,.21)),(.3,.5,.7),30.,(.3,.7),.4,.002); al.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.7
P=[(.42+.24*t+.02*math.sin(t*7),-.16+.10*math.sin(t*3),0) for t in np.linspace(0,1,40)]; pon(tubo([(x,y,f(x,y)+.010) for x,y,_ in P],.0050,8,'al'),al)
po=mat('polvo',(.62,.55,.43),.95) # polvo de hueso
for i in range(900): d=abs(r.gauss(0,.16)); a=r.uniform(0,6.28); x,y=.10+d*math.cos(a),-.08+d*.7*math.sin(a); s=r.uniform(.0012,.0035); o=malla('p',[(-s,-s,0),(s,-s,0),(0,s,0),(0,0,s*1.6)],[(0,1,3),(1,2,3),(2,0,3)]); pon(o,po,(x,y,f(x,y)+.001),(0,0,r.uniform(0,360)),False)
luz=[foco((-1.9,1.9,1.05),(.0,.0,0),34,(1.,.80,.56),.16)]; cielo=[foco((1.6,-1,3.2),(0,.2,0),46,(.60,.77,1.),1.4)]
camara((.12,-1.62,.92),(.02,.26,.02),50,f=5.6,foco=(.02,.02,.02))
dispara('mesa_'+mp,dict(luz=luz,cielo=cielo))
