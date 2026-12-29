# tierra.py: la última brasa vista de cerca. Hierba real (matas de hojas), franja carbonizada, ceniza y un tizón encendido. Blender/Cycles.
import bpy,sys,math,numpy as np
from mathutils import Vector,noise
a=sys.argv; KS=[int(x) for x in a[1].split(',')]; ESC=float(a[2]) if len(a)>2 else 1.; SM=int(a[3]) if len(a)>3 else 48; HI=int(a[4]) if len(a)>4 else 2
R=np.random.default_rng(7); NF=65
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SM; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.transparent_max_bounces=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; sc.render.threads_mode='FIXED'; sc.render.threads=HI; sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=int(1920*ESC),int(1080*ESC); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.9; sc.render.image_settings.file_format='PNG'
col=sc.collection
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def malla(n,v,f,m,uv=None,suave=True):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m)
    if suave: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None: at=me.attributes.new('h','FLOAT','POINT'); at.data.foreach_set('value',uv)
    o=bpy.data.objects.new(n,me); return o
def borde(x): return .95+.22*noise.noise(Vector((x*.8,3.,0)))+.10*noise.noise(Vector((x*3.1,9.,0)))+.05*noise.noise(Vector((x*9,1.,0))) # la hierba viva empieza más allá de esta línea
def z(x,y): return .10*noise.noise(Vector((x*.7,y*.7,2)))+.045*noise.noise(Vector((x*2.3,y*2.3,5)))+.016*noise.noise(Vector((x*8,y*8,1)))+.055*max(0,y)+.012*abs(noise.noise(Vector((x*21,y*21,1))))
def quem(x,y): return min(max((borde(x)-y)/.35+.5,0),1)*min(max((y+4.2)/.5,0),1)
# suelo
N=520; xs=np.linspace(-1,1,N); xs=np.sign(xs)*np.abs(xs)**1.7*12; ys=xs.copy(); v=[(x,y,z(x,y)) for y in ys for x in xs]; f=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)]
m,n,l=mat('suelo'); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.95; tc=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=34; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.7; cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.36; e[0].color=(.006,.005,.005,1); e[1].position=.72; e[1].color=(.10,.095,.09,1); x_=cr.color_ramp.elements.new(.56); x_.color=(.022,.019,.017,1)
bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.012; l.new(tc.outputs['Object'],no.inputs['Vector']); l.new(no.outputs['Fac'],cr.inputs['Fac']); l.new(cr.outputs['Color'],b.inputs['Base Color']); l.new(no.outputs['Fac'],bu.inputs['Height']); l.new(bu.outputs['Normal'],b.inputs['Normal'])
# brasas sueltas en la ceniza: grietas de ruido que laten
n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=5.5; n2.inputs['Detail'].default_value=2; n3=n.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=60; n3.inputs['Detail'].default_value=6
mm=n.new('ShaderNodeMapRange'); mm.inputs[1].default_value=.665; mm.inputs[2].default_value=.76; m3=n.new('ShaderNodeMapRange'); m3.inputs[1].default_value=.50; m3.inputs[2].default_value=.68; mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mk=n.new('ShaderNodeMath'); mk.operation='MULTIPLY'; mk.inputs[1].default_value=.9
for q in (n2,n3): l.new(tc.outputs['Object'],q.inputs['Vector'])
l.new(n2.outputs['Fac'],mm.inputs[0]); l.new(n3.outputs['Fac'],m3.inputs[0]); l.new(mm.outputs[0],mu.inputs[0]); l.new(m3.outputs[0],mu.inputs[1]); l.new(mu.outputs[0],mk.inputs[0]); l.new(mk.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1.,.16,.015,1)
col.objects.link(malla('suelo',v,f,m))
# matas
def hoja(alto,ancho,inc,az,x0,y0,seg=6):
    V=[];h=[]; d=np.array([math.cos(az),math.sin(az)]); p=np.array([-d[1],d[0]])
    for i in range(seg+1):
        t=i/seg; w=ancho*(1-t**1.6)*.5+.0003; q=d*inc*alto*t**2.0; zz=alto*(t-.28*inc*t**3); V+=[(x0+q[0]-p[0]*w,y0+q[1]-p[1]*w,zz),(x0+q[0]+p[0]*w,y0+q[1]+p[1]*w,zz)]; h+=[t,t]
    return V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)],h
def mata(nm,num,al,an,rad,m,inc=(.15,1.1)):
    V=[];F=[];U=[]
    for _ in range(num):
        r=rad*math.sqrt(R.random()); th=R.uniform(0,6.283); v,f,h=hoja(al*R.uniform(.55,1.1),an*R.uniform(.7,1.3),R.uniform(*inc),th+R.normal(0,.7),r*math.cos(th),r*math.sin(th)); k=len(V); V+=v; F+=[tuple(i+k for i in q) for q in f]; U+=h
    return malla(nm,V,F,m,U)
def mhoja(nm,c0,c1,c2,rough=.6):
    m,n,l=mat(nm); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; at=n.new('ShaderNodeAttribute'); at.attribute_name='h'; cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(*c0,1); e[1].color=(*c2,1); q=e.new(.55); q.color=(*c1,1); oi=n.new('ShaderNodeObjectInfo'); hs=n.new('ShaderNodeHueSaturation'); mr=n.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.55; mr.inputs[4].default_value=1.35; l.new(oi.outputs['Random'],mr.inputs[0]); l.new(mr.outputs[0],hs.inputs['Value']); l.new(at.outputs['Fac'],cr.inputs['Fac']); l.new(cr.outputs['Color'],hs.inputs['Color']); l.new(hs.outputs['Color'],b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value=0; return m
mv=mhoja('viva',(.05,.06,.02),(.16,.17,.06),(.38,.33,.16)); ms=mhoja('seca',(.02,.012,.006),(.10,.055,.02),(.02,.014,.01)); mq=mhoja('quemada',(.004,.004,.004),(.008,.007,.006),(.03,.027,.025),.8)
A=[mata('v%d'%i,95,.46,.0065,.085,mv) for i in range(5)]; Bq=[mata('s%d'%i,55,.24,.006,.07,ms,(.3,1.5)) for i in range(4)]; C=[mata('q%d'%i,26,.085,.005,.06,mq,(.2,1.9)) for i in range(5)]
def pon(o,x,y,s,rot,inc=0): q=bpy.data.objects.new('i',o.data); q.location=(x,y,z(x,y)-.006); q.scale=(s,s,s*R.uniform(.8,1.2)); q.rotation_euler=(inc*R.normal(0,.2),inc*R.normal(0,.2),rot); col.objects.link(q)
nv=0
for _ in range(24000):
    x=R.uniform(-8,8); y=R.uniform(-4.6,11); q=quem(x,y); g=noise.noise(Vector((x*1.3,y*1.3,8)))
    if math.hypot(x,y)<.10: continue
    if q<.12 and R.random()<.80+g: pon(A[R.integers(5)],x,y,R.uniform(.65,1.35),R.uniform(0,6.28)); nv+=1
    elif q<.75 and R.random()<.55: pon(Bq[R.integers(4)],x,y,R.uniform(.5,1.1),R.uniform(0,6.28))
    elif R.random()<.22+.4*g and math.hypot(x,y)<4.5: pon(C[R.integers(5)],x,y,R.uniform(.5,1.4),R.uniform(0,6.28),1)
# tizones: ramas partidas, con grietas encendidas
mt,n,l=mat('tizon'); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.75; b.inputs['Base Color'].default_value=(.010,.009,.009,1); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.,1.,.55); vo=n.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=74; no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=17; no.inputs['Detail'].default_value=5; mx=n.new('ShaderNodeMixRGB'); mx.inputs[0].default_value=.09
l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],mx.inputs[1]); l.new(no.outputs['Color'],mx.inputs[2]); l.new(tc.outputs['Object'],no.inputs['Vector']); l.new(mx.outputs[0],vo.inputs['Vector'])
gr=n.new('ShaderNodeMapRange'); gr.inputs[1].default_value=.11; gr.inputs[2].default_value=.0; l.new(vo.outputs['Distance'],gr.inputs[0]); po=n.new('ShaderNodeMath'); po.operation='POWER'; po.inputs[1].default_value=2.6; l.new(gr.outputs[0],po.inputs[0]); nn=n.new('ShaderNodeMapRange'); nn.inputs[1].default_value=.45; nn.inputs[2].default_value=.68; l.new(no.outputs['Fac'],nn.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(po.outputs[0],mu.inputs[0]); l.new(nn.outputs[0],mu.inputs[1])
ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.012; l.new(nn.outputs[0],ad.inputs[0]); l.new(mu.outputs[0],ad.inputs[2]); BR=n.new('ShaderNodeMath'); BR.operation='MULTIPLY'; BR.inputs[1].default_value=20.; l.new(ad.outputs[0],BR.inputs[0]); l.new(BR.outputs[0],b.inputs['Emission Strength'])
cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(1.,.045,.002,1); e[1].color=(1.,.26,.035,1); e[1].position=.8; l.new(ad.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Emission Color']); bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.006; bu.invert=True; l.new(gr.outputs[0],bu.inputs['Height']); l.new(bu.outputs['Normal'],b.inputs['Normal'])
az=n.new('ShaderNodeValToRGB'); e=az.color_ramp.elements; e[0].position=.34; e[0].color=(.040,.038,.037,1); e[1].position=.58; e[1].color=(.007,.006,.006,1); n9=n.new('ShaderNodeTexNoise'); n9.inputs['Scale'].default_value=95; n9.inputs['Detail'].default_value=8; n9.inputs['Roughness'].default_value=.75; l.new(tc.outputs['Object'],n9.inputs['Vector']); l.new(n9.outputs['Fac'],az.inputs[0]); l.new(az.outputs[0],b.inputs['Base Color']) # ceniza clara sobre el carbón
mf=mt.copy(); [setattr(q.inputs[1],'default_value',.0) for q in mf.node_tree.nodes if q.type=='MATH' and q.operation=='MULTIPLY' and abs(q.inputs[1].default_value-20)<.1]
def tizon(L,r,m,loc,rot,sem):
    V=[];F=[];n1,n2=90,40
    for i in range(n1):
        t=i/(n1-1); ta=min(1,(t/.05)**.5,((1-t)/.08)**.5) if 0<t<1 else .05
        for j in range(n2):
            a_=2*math.pi*j/n2; p=Vector((math.cos(a_)*1.6,math.sin(a_)*1.6,t*L*22+sem)); q=r*ta*(1+.28*noise.noise(p)+.13*noise.noise(p*3)); V.append((q*math.cos(a_)+.12*L*math.sin(t*2.6+sem),q*math.sin(a_)*.85,(t-.5)*L+.012*noise.noise(p*4)))
    F=[(i*n2+j,i*n2+(j+1)%n2,(i+1)*n2+(j+1)%n2,(i+1)*n2+j) for i in range(n1-1) for j in range(n2)]; o=malla('t',V,F,m); o.location=loc; o.rotation_euler=rot; col.objects.link(o)
z0=z(0,0); tizon(.30,.030,mt,(0,0,z0+.030),(1.50,.10,1.25),1.); tizon(.20,.020,mt,(.06,.09,z0+.026),(1.62,0,.3),5.); tizon(.34,.018,mf,(-.24,.18,z0+.022),(1.52,.1,2.2),9.); tizon(.42,.022,mf,(.42,.30,z(.42,.30)+.022),(1.5,0,.9),14.); tizon(.26,.016,mf,(.22,-.24,z(.22,-.24)+.016),(1.55,0,1.9),20.)
for k in range(26): 
    x,y=R.normal(0,1.0,2); 
    if y<.8 and math.hypot(x,y)>.25: tizon(R.uniform(.06,.24),R.uniform(.006,.013),mf,(x,y,z(x,y)+.010),(1.55,R.normal(0,.1),R.uniform(0,3.1)),30.+k)
# piedrecitas
m,n,l=mat('piedra'); n['Principled BSDF'].inputs['Base Color'].default_value=(.045,.043,.042,1); n['Principled BSDF'].inputs['Roughness'].default_value=.85
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); ico=bpy.context.object
for v_ in ico.data.vertices: v_.co*=1+.35*noise.noise(v_.co*1.4)
ico.data.materials.append(m); ico.location=(0,0,-50)
for _ in range(420):
    x,y=R.normal(0,1.3,2); 
    if math.hypot(x,y)<.12 or y>1.: continue
    q=bpy.data.objects.new('p',ico.data); s=.004+.016*R.random()**4; q.location=(x,y,z(x,y)+s*.2); q.scale=(s,s*R.uniform(.6,1),s*.6); q.rotation_euler=(0,0,R.uniform(0,6)); col.objects.link(q)
# luz: luna, cielo nocturno y la brasa
def luz(t,e,c,loc,rot=(0,0,0),r=.0): L=bpy.data.lights.new('l',t); L.energy=e; L.color=c; o=bpy.data.objects.new('l',L); o.location=loc; o.rotation_euler=rot; col.objects.link(o); return L
lu=luz('SUN',2.9,(.62,.76,1.),(0,0,5),(math.radians(50),math.radians(-22),math.radians(35))); lu.angle=.02
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.075,.11,.18,1); W.node_tree.nodes['Background'].inputs[1].default_value=1.0
BL=luz('POINT',3.,(1.,.30,.06),(.01,-.05,z0+.13)); BL.shadow_soft_size=.05; tz=[o for o in col.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==mt]; lc=bpy.data.collections.new('sinluz'); [lc.objects.link(o) for o in tz]; Bo=[o for o in col.objects if o.type=='LIGHT' and o.data==BL][0]; Bo.light_linking.receiver_collection=lc; [setattr(q.light_linking,'link_state','EXCLUDE') for q in lc.collection_objects]
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); sc.camera=co; cam.lens=36/(2*math.tan(math.radians(55)/2)); cam.dof.use_dof=True; cam.clip_start=.01
T=Vector((0,0,z0+.045)); dv=Vector((.32,-.88,.52)).normalized()
import time
for k in KS:
    t_=time.time()
    t=k/30; dist=7.2*math.exp(-1.31*t); s=t/(NF/30); d=(dv+Vector((-.25*s,0,-.12*s))).normalized(); co.location=T+d*dist+Vector((0,0,.02)); o_=(T-co.location); co.rotation_euler=o_.to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=dist; cam.dof.aperture_fstop=max(1.2,9*min(1,dist/1.6)*.55)
    pul=1+.16*math.sin(t*6.1)+.08*math.sin(t*14.7); [setattr(q.inputs[1],'default_value',(4.5+5.*s)*pul) for q in mt.node_tree.nodes if q==BR]; BL.energy=(2.2+1.6*s)*pul
    sc.render.filepath='/tmp/m/te/r/%s%04d.png'%('' if ESC==1 else 'p',k); bpy.ops.render.render(write_still=True); print('K',k,round(time.time()-t_,1),flush=True)
