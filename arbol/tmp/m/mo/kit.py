"""kit.py: piezas del Dundonald para Cycles (hierba, tierra cortada, ramas, lona, piedra, papel, brasas). Se apoya en mesa3d.py."""
import sys,os,math,random; sys.path.insert(0,'/tmp/m/mo'); sys.path.insert(0,'/opt/bpy')
import numpy as np,bpy; from mathutils import Vector,Matrix,noise as N; from mesa3d import *; from mesa3d import _nodo
import mesa3d
PV=os.environ.get('PV') # vista previa
def ru(x,y,z=0.,o=5): return N.fractal(Vector((x,y,z)),.9,2.1,o)
def rampa(m,sale,cols,pos,entra=None):
    r=_nodo(m,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for q,c,p in zip(e,cols,pos): q.position=p; q.color=(*c,1)
    m.node_tree.links.new(sale,r.inputs[0]); return r
def noisemat(n,cols,pos,esc=3.,rug=(.6,.95),bump=.6,dist=.03,det=12,dis=.4,estira=(1,1,1),esc2=None,esp=.3,obj='Object'):
    """material con color por ruido a dos escalas, rugosidad variable y relieve"""
    m=mat(n,cols[0],.8,esp=esp); L=m.node_tree.links; b=m.node_tree.nodes['Principled BSDF']; co=_nodo(m,'ShaderNodeTexCoord'); mp=_nodo(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=estira
    if obj=='Mundo': g=_nodo(m,'ShaderNodeNewGeometry'); L.new(g.outputs['Position'],mp.inputs[0])
    else: L.new(co.outputs[obj],mp.inputs[0])
    a=_nodo(m,'ShaderNodeTexNoise',Scale=esc,Detail=det,Roughness=.62,Distortion=dis); L.new(mp.outputs[0],a.inputs['Vector']); r=rampa(m,a.outputs[0],cols,pos); f=_nodo(m,'ShaderNodeTexNoise',Scale=esc2 or esc*9,Detail=8,Roughness=.7); L.new(mp.outputs[0],f.inputs['Vector'])
    k=_nodo(m,'ShaderNodeMapRange'); k.inputs['From Min'].default_value=.25; k.inputs['From Max'].default_value=.75; k.inputs['To Min'].default_value=.45; k.inputs['To Max'].default_value=1.35; L.new(f.outputs[0],k.inputs[0]); mu=_nodo(m,'ShaderNodeVectorMath',operation='SCALE'); L.new(r.outputs[0],mu.inputs[0]); L.new(k.outputs[0],mu.inputs['Scale']); L.new(mu.outputs[0],b.inputs['Base Color'])
    q=_nodo(m,'ShaderNodeMapRange'); q.inputs['From Min'].default_value=.3; q.inputs['From Max'].default_value=.7; q.inputs['To Min'].default_value,q.inputs['To Max'].default_value=rug; L.new(a.outputs[0],q.inputs[0]); L.new(q.outputs[0],b.inputs['Roughness'])
    ad=_nodo(m,'ShaderNodeMath',operation='MULTIPLY_ADD'); ad.inputs[1].default_value=.6; L.new(a.outputs[0],ad.inputs[0]); L.new(f.outputs[0],ad.inputs[2]); bu=_nodo(m,'ShaderNodeBump',Strength=bump,Distance=dist); L.new(ad.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
tierra=lambda n='tierra':noisemat(n,((.010,.007,.005),(.030,.019,.012),(.075,.048,.028),(.13,.095,.065)),(.28,.47,.60,.74),2.2,(.75,1.),.9,.03)
roca=lambda n='roca',mojada=False:noisemat(n,((.018,.018,.019),(.055,.052,.050),(.12,.112,.10),(.20,.19,.165)),(.28,.45,.60,.78),1.3,(.18,.55) if mojada else (.6,.95),.9,.05)
madera_mar=lambda n='mar',a=(.10,.085,.068),b=(.36,.32,.265):noisemat(n,(tuple(x*.35 for x in a),a,b),(.30,.45,.70),2.,(.6,.95),.7,.012,estira=(1.,9.,9.))
corteza=lambda n='corteza':noisemat(n,((.030,.022,.017),(.085,.068,.052),(.21,.18,.145)),(.3,.5,.72),6.,(.7,.98),.9,.012,estira=(1,1,1))
hueso=lambda n='hueso':noisemat(n,((.42,.34,.22),(.66,.58,.43),(.80,.74,.60)),(.3,.5,.7),4.,(.30,.6),.25,.004,esp=.5)
def lona(n='lona',col=((.20,.175,.135),(.40,.355,.285),(.56,.51,.42)),hilo=260.,bump=.5):
    m=noisemat(n,col,(.28,.48,.70),1.4,(.8,1.),.4,.006); L=m.node_tree.links; b=m.node_tree.nodes['Principled BSDF']; uv=_nodo(m,'ShaderNodeTexCoord'); h=[]
    for d in ('X','Y'): w=_nodo(m,'ShaderNodeTexWave',Scale=hilo/6.283,Distortion=.6,Detail=1.); w.bands_direction=d; L.new(uv.outputs['UV'],w.inputs['Vector']); h.append(w)
    mx=_nodo(m,'ShaderNodeMath',operation='ADD'); L.new(h[0].outputs[1],mx.inputs[0]); L.new(h[1].outputs[1],mx.inputs[1]); bu=_nodo(m,'ShaderNodeBump',Strength=bump,Distance=.004); L.new(mx.outputs[0],bu.inputs['Height']); L.new(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal']); L.new(bu.outputs[0],b.inputs['Normal']); return m
def emite(n,col,f):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=f; b.inputs['Base Color'].default_value=(.01,.008,.006,1); b.inputs['Roughness'].default_value=.95; return m
def brasa_mat(n='brasa',f=14.): # carbón con grietas encendidas y ceniza encima
    m=noisemat(n,((.008,.007,.007),(.03,.028,.027),(.30,.28,.26)),(.35,.55,.72),3.,(.8,1.),1.,.05); L=m.node_tree.links; b=m.node_tree.nodes['Principled BSDF']; co=_nodo(m,'ShaderNodeTexCoord'); a=_nodo(m,'ShaderNodeTexNoise',Scale=2.6,Detail=9,Roughness=.68,Distortion=1.2); L.new(co.outputs['Object'],a.inputs['Vector']); r=rampa(m,a.outputs[0],((0,0,0),(.55,.035,.002),(1.,.20,.02),(1.,.52,.12)),(.44,.52,.61,.75)); L.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=f; return m
def tubo(P,R,n=9,nom='tubo',bul=0.,sem=0): # tubo de radio variable que sigue un camino; bul=bultos
    P=[Vector(p) for p in P]; v=[];f=[]; up=Vector((.13,.21,1)).normalized()
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=up-t*up.dot(t)
        if a.length<.05: a=Vector((1,0,0))-t*t.x
        a.normalize(); up=a; b=t.cross(a); r=R(i/(len(P)-1)) if callable(R) else R
        for k in range(n): w=2*math.pi*k/n; q=r*(1+bul*ru(p.x*5+math.cos(w)+sem,p.y*5+math.sin(w),p.z*5)); v.append(p+a*math.cos(w)*q+b*math.sin(w)*q)
    for i in range(len(P)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+= [tuple(range(n))[::-1],tuple((len(P)-1)*n+k for k in range(n))]; return malla(nom,[tuple(x) for x in v],f)
def camino(a,b,n=24,tor=.12,sem=0,cae=0.): # de a a b, torcido como una rama
    a,b=Vector(a),Vector(b); L=(b-a).length; o=[]
    for i in range(n+1):
        u=i/n; e=math.sin(math.pi*u)**.6*L*tor; o.append(a.lerp(b,u)+Vector((ru(u*3+sem,1.3,0),ru(u*3+sem,7.7,2),ru(u*3+sem,3.1,5)))*e*1.7+Vector((0,0,-cae*L*4*u*(1-u))))
    return o
def rama(a,b,r,m,tor=.12,sem=0,cae=0.,hijas=0,fino=.45):
    P=camino(a,b,26,tor,sem,cae); o=pon(tubo(P,lambda u:r*(1-(1-fino)*u)*(1+.12*math.sin(u*31+sem)),10,'rama',.35,sem),m); q=random.Random(sem+91)
    for i in range(hijas):
        k=q.randrange(6,22); d=(P[k+1]-P[k]).normalized(); w=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(.4,1))).normalized(); l=(Vector(b)-Vector(a)).length*q.uniform(.12,.30); pon(tubo(camino(P[k],P[k]+(d*.7+w*.7)*l,10,.18,sem+i*7),lambda u:r*.42*(1-.7*u),7,'ramita',.3,sem+i),m)
    return o
def piedra(loc,s,m,sem=0,sub=4,apl=.7,irr=.42):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object
    for v in o.data.vertices:
        c=v.co.normalized(); k=1+irr*ru(c.x*1.1+sem*3.7,c.y*1.1,c.z*1.1,4); k=min(k,1+.22*irr); v.co=c*k
    o.scale=(s*(1+.3*math.sin(sem*2.1)),s*(1+.25*math.cos(sem*1.7)),s*apl); return pon(o,m,loc,(0,0,sem*47%360))
HV=None
def matas(n=9,h=.55,sem=3,finas=False): # variantes de mata de hierba alta de isla, con hojas que cuelgan
    global HV; r=random.Random(sem)
    def hoja(nm,c):
        m=mat(nm,c,.6); T=m.node_tree; b=T.nodes['Principled BSDF']; t=_nodo(m,'ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(c[0]*1.6,c[1]*1.6,c[2],1); mi=_nodo(m,'ShaderNodeMixShader'); mi.inputs[0].default_value=.35; ou=T.nodes['Material Output']; T.links.new(b.outputs[0],mi.inputs[1]); T.links.new(t.outputs[0],mi.inputs[2]); T.links.new(mi.outputs[0],ou.inputs[0]); return m
    M=[hoja('h%d'%i,c) for i,c in enumerate(((.050,.072,.024),(.085,.098,.034),(.17,.150,.068),(.25,.205,.105)))]; HV=[]
    for q in range(n):
        V_=[];F=[];K=[]
        for _ in range(150 if not finas else 70):
            an=r.uniform(0,6.283); d=abs(r.gauss(0,.07)); H=h*r.uniform(.5,1.15); ca=r.uniform(.5,2.1); w=r.uniform(.004,.009); x,y=d*math.cos(an),d*math.sin(an); an+=r.gauss(0,.4); dx,dy=math.cos(an),math.sin(an); X=0;Z=-.03; a=math.pi/2-.12-d; b=len(V_); n_=7; tw=r.uniform(-.5,.5)
            for i in range(n_+1): u=i/n_; ww=w*(1-u**1.8)+.0006; V_+=[(x+dx*X-dy*ww,y+dy*X+dx*ww,Z+tw*ww),(x+dx*X+dy*ww,y+dy*X-dx*ww,Z-tw*ww)]; X+=math.cos(a)*H/n_; Z+=math.sin(a)*H/n_; a-=ca/n_*(1+1.3*u)
            k=r.choices((0,1,2,3),(3,4,4,2))[0]
            for i in range(n_): F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2)); K.append(k)
        o=malla('mata',V_,F); [o.data.materials.append(m) for m in M]; o.data.polygons.foreach_set('material_index',K); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); o.location=(0,0,-500); o.hide_render=True; HV.append(o)
    return HV
def siembra(pts,esc=(.7,1.3),viento=(.0,.0),sem=4): # pts: (x,y,z)
    r=random.Random(sem)
    for p in pts:
        o=HV[r.randrange(len(HV))]; c=bpy.data.objects.new('mt',o.data); bpy.context.collection.objects.link(c); s=r.uniform(*esc); c.location=p; c.scale=(s,s,s*r.uniform(.8,1.15)); c.rotation_euler=(viento[1]+r.gauss(0,.10),viento[0]+r.gauss(0,.10),0); c.rotation_mode='XYZ'; e=r.uniform(0,6.283); c.matrix_basis=Matrix.Translation(p)@Matrix.Rotation(viento[0],4,'Y')@Matrix.Rotation(viento[1],4,'X')@Matrix.Rotation(e,4,'Z')@Matrix.Diagonal((s,s,s,1))
def terreno(f,x0,x1,y0,y1,n,m,nom='suelo'):
    ny=max(4,int(n*(y1-y0)/(x1-x0))); v=[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/ny,0) for j in range(ny+1) for i in range(n+1)]; v=[(x,y,f(x,y)) for x,y,_ in v]; F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(ny) for i in range(n)]; return pon(malla(nom,v,F),m)
def tela(f,nu,nv,m,nom='tela',gr=.004): # f(u,v)->(x,y,z)
    v=[];uv=[]
    for j in range(nv+1):
        for i in range(nu+1): v.append(tuple(f(i/nu,j/nv))); uv.append((i/nu,j/nv))
    F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o=pon(malla(nom,v,F,uv),m)
    if gr: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=gr
    return o
def foco(loc,mira,en,col,r=.3,cono=None): o=lampara(loc[:2],loc[2],r,en,col,mira,'SPOT' if cono else 'AREA',cono); return o
def punto(loc,en,col,r=.05): d=bpy.data.lights.new('p','POINT'); d.energy=en; d.color=col; d.shadow_soft_size=r; o=bpy.data.objects.new('p',d); o.location=loc; bpy.context.collection.objects.link(o); return o
FR,CA=(.50,.68,1.),(1.,.56,.24)
def dispara(nom,luces,w=2880,h=1620,spp=80,amb=(.010,.016,.026)):
    w,h,spp=int(w*.75),int(h*.75),int(os.environ.get('SPP','18'))
    if PV: w,h,spp=int(w*float(PV)),int(h*float(PV)),16
    saca(nom,luces,w,h,spp,amb)

def fondo(img,y,ancho,z,f=1.,x=0.): # vista real del relieve, detrás de todo; z = altura del centro
    im=bpy.data.images.load('/tmp/m/dun/f_%s.png'%img,check_existing=True); h=ancho*im.size[1]/im.size[0]; m=bpy.data.materials.new('fo'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new('ShaderNodeTexImage'); t.image=im; e=n.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=f; o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(t.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
    p=malla('fondo',[(x-ancho/2,y,z-h/2),(x+ancho/2,y,z-h/2),(x+ancho/2,y,z+h/2),(x-ancho/2,y,z+h/2)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(p,m,suave=False); p.visible_diffuse=p.visible_glossy=p.visible_shadow=False; return p
