# matorral de ramas torcidas y, en medio, lo único recto: un poste con letras
from kit import *; limpia(); r=random.Random(21); C=corteza(); T_=noisemat('musgo',((.010,.013,.006),(.030,.042,.014),(.070,.085,.028),(.10,.07,.04)),(.3,.48,.62,.8),2.4,(.8,1.),1.,.05)
f=lambda x,y:.16*ru(x*.5,y*.5,1)+.05*ru(x*2.4,y*2.4)+.10*max(0,abs(x)-1.2)
terreno(f,-6,6,-2,12,240,T_)
MU=noisemat('cortm',((.028,.022,.016),(.10,.085,.06),(.055,.075,.022),(.15,.135,.10)),(.3,.48,.60,.78),4.,(.75,1.),1.,.02)
def tronco(x,y,sem): # rata: varios brazos que se abren y se curvan hacia el claro
    q=random.Random(sem); z=f(x,y)-.05
    for i in range(q.randrange(3,5)):
        a=q.uniform(0,6.28); h=q.uniform(1.8,3.2); dx=q.uniform(.5,1.6)*(-1 if x>0 else 1); P=camino((x,y,z),(x+dx+.5*math.cos(a),y+.8*math.sin(a),z+h),40,.16,sem*7+i,-.02); R0=q.uniform(.05,.10); pon(tubo(P,lambda u,R0=R0:R0*(1-.72*u),12,'tr',.4,sem+i),MU)
        for k in range(7): j=q.randrange(12,38); d=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(.7,.6))).normalized(); l=q.uniform(.5,1.2); S=camino(P[j],P[j]+d*l,26,.13,sem+i*9+k); pon(tubo(S,lambda u:.020*(1-.75*u),7,'rm',.3,k),MU); HOJ.append((S[-1],S[11]))
HOJ=[]
for i,(x,y) in enumerate(((-1.7,.6),(1.75,.9),(-2.4,2.6),(2.5,2.9),(-1.6,4.2),(1.9,5.0),(-3.4,5.4),(3.6,6.4),(-.9,7.6),(1.2,8.4),(-2.6,8.6),(0.2,10.4),(3.0,9.6),(-4.2,1.2),(4.2,1.8),(-1.4,6.2),(.9,6.6),(-.2,9.),(2.2,7.4),(-3.,7.2),(-.9,11.2),(1.6,11.2))): tronco(x,y,i+3)
hm=[mat('hj%d'%i,c,.45) for i,c in enumerate(((.022,.045,.012),(.040,.070,.018),(.075,.095,.028)))]; V_=[];F_=[];K_=[]
for p,q_ in HOJ:
    for _ in range(64):
        o=(p if r.random()<.75 else q_)+Vector((r.gauss(0,.062),r.gauss(0,.062),r.gauss(.01,.05)))
        if abs(o.x-.1)<.75 and o.y<3.2: continue
        if o.y<1.0: continue; a=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.4,.6))).normalized(); b=a.cross(Vector((r.gauss(0,1),r.gauss(0,1),1))).normalized(); l=r.uniform(.040,.075); w=l*.24; n=len(V_); V_+=[tuple(o),tuple(o+a*l*.5+b*w),tuple(o+a*l),tuple(o+a*l*.5-b*w)]; F_.append((n,n+1,n+2,n+3)); K_.append(r.randrange(3))
h=malla('hojas',V_,F_); [h.data.materials.append(m) for m in hm]; h.data.polygons.foreach_set('material_index',K_)
matas(7,.45,6); P=[]
for _ in range(900):
    x,y=r.uniform(-5,5),r.uniform(-1.2,10)
    if abs(x)<.55+.2*r.random() and y<4.2: continue
    P.append((x,y,f(x,y)))
siembra(P,(.4,1.),(.1,.1),3)
PO=noisemat('poste',((.075,.066,.055),(.20,.18,.15),(.36,.335,.29)),(.3,.5,.72),2.4,(.7,.95),.8,.012,estira=(8.,8.,.7)); TB=noisemat('tabla',((.12,.105,.085),(.27,.245,.205),(.44,.41,.355)),(.3,.5,.72),2.2,(.7,.95),.8,.010,estira=(.7,8.,8.))
PX,PY=.10,3.0; Z=f(PX,PY); caja(.10,.10,1.85,PO,(PX,PY,Z+.80),(0,1.2,0),b=.008)
def tablon(w,al,z,g): caja(w,.030,al,TB,(PX,PY-.066,z),(0,g,0),b=.006)
tablon(1.10,.36,Z+1.42,-1.5)
import bpy; fu=bpy.data.fonts.load('/tmp/out/f/'+[x for x in os.listdir('/tmp/out/f') if 'Newsreader' in x and ('Bold' in x or 'Semi' in x or 'Medium' in x)][0]); NG=mat('letra',(.010,.009,.008),.9)
for t,z,s in (('AL DEPÓSITO',Z+1.462,.128),('4 MILLAS',Z+1.322,.128)):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=fu; c.size=s; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0008; c.space_character=1.06; o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.data.materials.append(NG); o.location=(PX,PY-.0825,z); o.rotation_euler=(math.radians(90),math.radians(-1.5),0)
for x,z in ((PX-.47,Z+1.44),(PX+.47,Z+1.38)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.008,location=(x,PY-.082,z)); pon(bpy.context.object,mat('clavo',(.08,.04,.025),.6,.6),(x,PY-.082,z))
haz=[foco((1.6,7.5,6.5),(PX,PY-.3,1.0),1500,(1.,.86,.62),.35,38),foco((-1.5,-.6,3.6),(PX,PY,1.35),110,(1.,.88,.68),.25,26)]; cielo=[foco((0,3,7),(0,3,0),520,(.66,.84,.95),4.),foco((0,-1.6,1.9),(0,4,1.),30,(.62,.80,.92),1.2)]
camara((-.10,-1.25,1.22),(.06,3.0,1.22),40)
def niebla_():
    m=bpy.data.materials.new('nb'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new('ShaderNodeTexCoord'); s=n.nodes.new('ShaderNodeSeparateXYZ'); r_=n.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position=.05; r_.color_ramp.elements[0].color=(.006,.010,.009,1); r_.color_ramp.elements[1].position=.95; r_.color_ramp.elements[1].color=(.11,.145,.15,1); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(t.outputs['Generated'],s.inputs[0]); n.links.new(s.outputs['Z'],r_.inputs[0]); n.links.new(r_.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
fondo_=malla('fondo',[(-9,13,-2),(9,13,-2),(9,13,9),(-9,13,9)],[(0,1,2,3)]); pon(fondo_,niebla_())
dispara('poste',dict(haz=haz,cielo=cielo),2880,1620,96,(.012,.020,.018))
