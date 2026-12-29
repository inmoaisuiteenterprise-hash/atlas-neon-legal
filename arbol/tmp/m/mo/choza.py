# choza.py: la casa en ruinas en 3D real. Fotogramas clave de Cycles + geometría exacta para los intermedios (une_l). choza.py e|c [ancho spp k0,k1..]
import sys,json,os,time; sys.path.insert(0,'/tmp/m/mo'); que=sys.argv[1]; W_=int(sys.argv[2]) if len(sys.argv)>2 else 1920; SP=int(sys.argv[3]) if len(sys.argv)>3 else 20; KS=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
sys.argv=['x']; from mesa3d import *; from mesa3d import _nodo; import numpy as np
limpia(); r=random.Random(11); R_=np.random.default_rng(11); D='/tmp/m/choza/%s/'%que; os.makedirs(D,exist_ok=True)
def vieja(n,a,b,mus=0.): # tablón gris a la intemperie, con verdín abajo
    m=madera(n,a,b,.55,(.72,.97),eje=(7,7,.7)); L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; col=p.inputs['Base Color'].links[0].from_socket; g=_nodo(m,'ShaderNodeNewGeometry'); se=_nodo(m,'ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],se.inputs[0]); no=_nodo(m,'ShaderNodeTexNoise',Scale=1.7,Detail=9); L.new(g.outputs['Position'],no.inputs['Vector'])
    k=_nodo(m,'ShaderNodeMapRange'); k.inputs['From Min'].default_value=2.6; k.inputs['From Max'].default_value=-.2; L.new(se.outputs['Z'],k.inputs['Value']); mu=_nodo(m,'ShaderNodeMath',operation='MULTIPLY'); L.new(k.outputs[0],mu.inputs[0]); k2=_nodo(m,'ShaderNodeMapRange'); k2.inputs['From Min'].default_value=.46; k2.inputs['From Max'].default_value=.62; L.new(no.outputs[0],k2.inputs['Value']); L.new(k2.outputs[0],mu.inputs[1]); mi=_nodo(m,'ShaderNodeMixRGB'); L.new(mu.outputs[0],mi.inputs[0]); L.new(col,mi.inputs[1]); mi.inputs[2].default_value=(.055,.075,.022,1); L.new(mi.outputs[0],p.inputs['Base Color'])
    bu=p.inputs['Normal'].links[0].from_node; bu.inputs['Strength'].default_value=.75; bu.inputs['Distance'].default_value=.05; return m
M=[vieja('v%d'%i,a,b) for i,(a,b) in enumerate((((.085,.076,.064),(.27,.245,.21)),((.065,.055,.045),(.21,.185,.155)),((.10,.092,.08),(.31,.29,.255)),((.055,.044,.034),(.18,.145,.11))))]; T1=lambda:M[r.randrange(4)]
def tablon(w,al,x,y,z=0.,rot=(0,0,0),g=.10): # canto roto arriba, comba y torsión ligeras
    n=16; m_=13; v=[];f=[]; ph=r.uniform(0,6); co=r.uniform(-.035,.035); sl=r.uniform(-.5,.5); ast=r.random()<.45; fr=r.uniform(.05,.17); rt=[max(0,sl*(i/m_-.5)*(.9 if ast else .25)+.2+(r.gauss(0,.05)-(fr if r.random()<.22 else 0) if ast else r.gauss(0,.008))) for i in range(m_+1)]
    for s in (0,1):
        for j in range(n+1):
            for i in range(m_+1):
                u=i/m_-.5; h=j/n; zz=h*al-(rt[i]*(h**14)); v.append((u*w+.02*math.sin(ph+h*4)+co*h*2,(s-.5)*g+co*3*(h-.5)**2+.02*math.sin(ph*2+h*3+u*2),zz))
    q=(n+1)*(m_+1); I=lambda s,j,i:s*q+j*(m_+1)+i
    for j in range(n):
        for i in range(m_): f+=[(I(0,j,i),I(0,j,i+1),I(0,j+1,i+1),I(0,j+1,i)),(I(1,j,i+1),I(1,j,i),I(1,j+1,i),I(1,j+1,i+1))]
        f+=[(I(1,j,0),I(0,j,0),I(0,j+1,0),I(1,j+1,0)),(I(0,j,m_),I(1,j,m_),I(1,j+1,m_),I(0,j+1,m_))]
    for i in range(m_): f+=[(I(0,n,i),I(0,n,i+1),I(1,n,i+1),I(1,n,i)),(I(1,0,i),I(1,0,i+1),I(0,0,i+1),I(0,0,i))]
    o=malla('tb',v,f); pon(o,T1(),(x,y,z),rot,False); o.modifiers.new('b','BEVEL').width=.008; return o
x=-8.5
while x<8.5:
    w=r.uniform(.40,.70); al=r.uniform(5.3,6.3); 
    if -3.9<x<-2.1: al=r.uniform(2.3,3.9)
    if 4.6<x<5.8: al=r.uniform(3.4,4.8)
    if not (.0<x+w/2<2.7): tablon(w,al,x+w/2,3.+r.uniform(-.06,.06),-.2,(r.uniform(-1.4,1.4),r.uniform(-1.5,1.5),0))
    x+=w+r.choice((.02,.03,.06,.12,.03))
for s in (-1,1): # paredes de los lados
    y=2.8
    while y>-6: w=r.uniform(.45,.7); (r.random()<.88) and tablon(w,r.uniform(5.2,6.2),s*8.3,y,-.2,(0,r.uniform(-1.5,1.5),90)); y-=w+r.choice((.03,.05,.14))
for z in (1.25,4.45): 
    for a,b in ((-8.4,-.05),(2.75,8.4)): caja(b-a,.18,.28,M[3],((a+b)/2,2.82,z+.03),(r.uniform(-2,2),r.uniform(-.5,.5),0),b=.02)
for x_ in (-.10,2.80): caja(.26,.22,5.4,M[1],(x_,2.95,2.5),(0,r.uniform(-1.5,1.5),0),b=.025)
caja(3.3,.30,.28,M[1],(1.35,2.93,4.93),(0,2.2,0),b=.025)
for i in range(3): tablon(.55,4.3,.75+.60*i,1.75-.10*i,.0,(-13,15+r.uniform(-1,1),-5)) # la puerta, vencida
for z in (1.0,3.2): caja(1.9,.09,.26,M[3],(1.55+z*.27,1.60+z*.10,z),(-13,15,-5),b=.015)
for i in range(7): # vigas y tablas del techo
    if i not in (3,): caja(.24,9.5,.30,M[1+i%2],(-7.2+2.4*i,-1.4,5.75+.03*i),(r.uniform(-1,1),0,r.uniform(-2,2)),b=.02)
for i in range(17):
    if i not in (4,5,10,11,12): tablon(.52,17.,-8.5,2.7-.56*i,6.05,(0,90,0))
tablon(.5,6.5,-6.4,-1.4,.12,(0,62,-24)); tablon(.42,4.8,3.9,1.6,.10,(2,-52,28)) # caídas del techo
for i in range(11): caja(r.uniform(.3,.5),r.uniform(1.6,4.),.09,T1(),(r.uniform(-6,6),r.uniform(-3.8,1.4),.05+.012*i),(r.uniform(-2,2),r.uniform(-3,3),r.uniform(0,180)),b=.012)
su=mat('tierra',(.062,.046,.030),.95); rugoso(su,1.3,1.,12,dist=.30)
n=120; v=[];f=[]; ruid=lambda x,y:.10*math.sin(x*.9+1)*math.cos(y*.7)+.05*math.sin(x*2.3+y*1.7)
for j in range(n+1):
    for i in range(n+1): X=-15+30*i/n; Y=-9+36*j/n; v.append((X,Y,ruid(X,Y)+(.5*max(0,Y-3.6)**.8*.35 if Y>3.6 else 0)))
for j in range(n):
    for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
pon(malla('suelo',v,f),su)
def hoja(n,c): # brizna: la luz la atraviesa
    m=mat(n,c,.62); N=m.node_tree; b=N.nodes['Principled BSDF']; t=_nodo(m,'ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(c[0]*1.7,c[1]*1.7,c[2]*1.1,1); mi=_nodo(m,'ShaderNodeMixShader'); mi.inputs[0].default_value=.42; ou=N.nodes['Material Output']; N.links.new(b.outputs[0],mi.inputs[1]); N.links.new(t.outputs[0],mi.inputs[2]); N.links.new(mi.outputs[0],ou.inputs[0]); return m
G_=[hoja('h%d'%i,c) for i,c in enumerate(((.060,.095,.028),(.085,.105,.035),(.17,.145,.065),(.24,.195,.10)))]; B=[([],[]) for _ in G_]
def brizna(x,y,h,an,ca,w,k): # cinco tramos que se curvan por su peso
    v,f=B[k]; b=len(v); z0=ruid(x,y)+(.5*max(0,y-3.6)**.8*.35 if y>3.6 else 0)-.02; dx,dy=math.cos(an),math.sin(an); X=0;Z=0; a=math.pi/2-.10; n=6
    for i in range(n+1):
        u=i/n; ww=w*(1-u**1.6)+.0012; v+=[(x+dx*X-dy*ww,y+dy*X+dx*ww,z0+Z),(x+dx*X+dy*ww,y+dy*X-dx*ww,z0+Z)]; X+=math.cos(a)*h/n; Z+=math.sin(a)*h/n; a-=ca/n*(1+1.2*u)
    for i in range(n): f.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
def mata(x,y,n,h):
    for _ in range(n): d=abs(r.gauss(0,.13)); q=r.uniform(0,6.283); k=r.choices((0,1,2,3),(3,4,3,2))[0]; brizna(x+d*math.cos(q),y+d*math.sin(q),h*r.uniform(.45,1.12),q+r.uniform(-.7,.7),r.uniform(.5,2.3)*(1.2 if k>1 else 1),r.uniform(.006,.013),k)
for _ in range(34): mata(r.gauss(1.4,.75),r.uniform(1.2,4.2),70,r.uniform(.8,1.7))
for _ in range(46): mata(r.uniform(-8,8),2.55-abs(r.gauss(0,.45)),50,r.uniform(.4,1.25))
for _ in range(230): mata(r.uniform(-11,11),3.6+9*r.random()**1.4,46,r.uniform(1.,1.9))
for _ in range(85): mata(r.uniform(-7.5,7.5),r.uniform(-4.2,2.),34,r.uniform(.3,1.05))
for x,y in ((-3.5,-4.9),(-3.0,-5.3),(4.2,-4.6),(3.6,-5.2),(4.7,-3.4)): mata(x,y,80,r.uniform(1.,1.5))
for _ in range(2600): brizna(r.uniform(-8,8),r.uniform(-6,3),r.uniform(.08,.30),r.uniform(0,6.28),r.uniform(.3,1.8),r.uniform(.004,.008),r.choice((0,1,2,2)))
for (v,f),m in zip(B,G_): pon(malla('hi',v,f),m,suave=True)
hj=mat('hojarasca',(.085,.055,.030),.9); v=[];f=[]
for _ in range(1500): x,y,a,s=r.uniform(-8,8),r.uniform(-6,3),r.uniform(0,6.28),r.uniform(.03,.085); z=ruid(x,y)+.02+r.uniform(0,.03); b=len(v); c,q=math.cos(a)*s,math.sin(a)*s; v+=[(x+c,y+q,z),(x-q*.5,y+c*.5,z+r.uniform(0,.03)),(x-c,y-q,z),(x+q*.5,y-c*.5,z+r.uniform(0,.03))]; f.append((b,b+1,b+2,b+3))
pon(malla('hoj',v,f),hj,suave=False)
import real; hie=mat('hierro'); real.hierro_viejo(hie,1.2); o=pon(torno('olla',[(0,0),(.34,.02),(.46,.16),(.50,.36),(.44,.56),(.40,.60),(.45,.66),(.42,.66),(.37,.60),(.41,.55),(.46,.36),(.42,.18),(.30,.06),(0,.05)]),hie,(-2.3,-.6,.16),(64,8,35))
for i in range(3): caja(.10,.10,.95,M[1],(-4.6+.5*(i-1),-.2+.35*(i%2),.45),(r.uniform(-9,9),r.uniform(-9,9),0),b=.01)
caja(1.5,.75,.09,M[2],(-4.6,-.05,.92),(4,-7,12),b=.015)
# fuera: el puerto entre la bruma
im=bpy.data.images.load('/tmp/m/choza/fondo.png'); fo=mat('fo',(0,0,0),1.); N=fo.node_tree; t=N.nodes.new('ShaderNodeTexImage'); t.image=im; e=N.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=2.4; N.links.new(t.outputs[0],e.inputs[0]); N.links.new(e.outputs[0],N.nodes['Material Output'].inputs[0]); a=46; o=pon(malla('fondo',[(-a,44,-17),(a,44,-17),(a,44,-17+2*a*960/1800),(-a,44,-17+2*a*960/1800)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]),fo,suave=False); o.visible_shadow=False
su_=bpy.data.lights.new('sol','SUN'); su_.energy=7.; su_.angle=math.radians(1.2); su_.color=(1.,.90,.76); o=bpy.data.objects.new('sol',su_); bpy.context.collection.objects.link(o); o.rotation_euler=(Vector((-.42,-1.,-.62))).to_track_quat('-Z','Y').to_euler()
lampara((0,-10),5.5,4.,520,(.62,.74,1.),(0,1,1.5)); lampara((-3,9),9,3.,1500,(.80,.90,1.),(0,1,0))
s=bpy.context.scene; wo=s.world or bpy.data.worlds.new('w'); s.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes.get('Background') or wo.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.52,.62,.75,1); bg.inputs[1].default_value=.34
s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=SP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=5; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; s.render.use_persistent_data=True; s.render.resolution_x=W_; s.render.resolution_y=W_*9//16; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.name for l in s.view_settings.bl_rna.properties['look'].enum_items] else 'None'; s.view_settings.exposure=.75; s.render.image_settings.file_format='PNG'; s.render.image_settings.compression=15
from plano3d import senda
if que=='e': N_,P,mm=245,senda([(0,-2.3,-8.3,2.55,.3,2.4,2.25),(.5,-.9,-7.3,2.25,.7,2.4,2.1),(1,.7,-6.1,1.95,1.1,2.6,1.95)]),30
else: N_,P,mm=129,senda([(0,3.3,-3.9,.82,.6,3.,1.35),(1,1.5,-3.1,1.12,1.2,3.4,1.55)]),28
def E(k):
    _s=lambda x,_:x-.45*math.sin(2*math.pi*x)/(2*math.pi)
    q=P(min(1,max(0,_s(k/(N_-1),.12)))); d=Vector((q[3]-q[0],q[4]-q[1],q[5]-q[2])); m=d.to_track_quat('-Z','Y').to_matrix().to_4x4(); m.translation=Vector(q[:3]); return m
cd=bpy.data.cameras.new('c'); cd.lens=mm; cd.sensor_width=36; ca=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(ca); s.camera=ca
ll=sorted(set(range(0,N_,4))|{N_-1}); json.dump(dict(llenos=ll,N=N_,m0=0,lente=[mm]*N_,cam={k:np.array(E(k)).tolist() for k in range(N_)}),open(D+'cam.json','w'))
if not KS:
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); TT=[]
    for q in dg.object_instances:
        o=q.object
        if o.type!='MESH': continue
        m4=np.array(q.matrix_world); me=o.to_mesh(); me.calc_loop_triangles(); V=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@m4[:3,:3].T+m4[:3,3]; t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); TT.append(V[t].reshape(-1,9).astype(np.float32)); o.to_mesh_clear()
    T_=np.concatenate(TT); T_.tofile(D+'tris.bin'); print('tris',len(T_),flush=True)
for k in KS or ll:
    o=D+('p%04d.png' if KS else 'c%04d.png')%k
    if not KS and os.path.exists(o): continue
    a=time.time(); ca.matrix_world=E(k); c.seed=7; s.render.filepath=D+'tmp.png'; bpy.ops.render.render(write_still=True); os.rename(D+'tmp.png',o); print('F',k,round(time.time()-a,1),flush=True)
