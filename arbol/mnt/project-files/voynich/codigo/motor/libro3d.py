"""libro3d.py: el libro en Cycles: pergamino flexible, cuadernillos irregulares y páginas reales. Unidad: 1 = ancho de una página"""
import sys; sys.path[:0]=['/opt/bpy','/tmp/m/mo','/mnt/project-files/voynich/codigo/motor']
from kit import *; from kit import _nodo; import json
PGD=os.environ.get('PG','/tmp/voy/pg/'); ASP=1.40
def foto(n,img,rug=.86,bump=.25,esc=40,esp=.22,dist=.006):
    m=mat(n,rug=rug,img=img if '/' in img else PGD+img+'.jpg',esp=esp); return rugoso(m,esc,bump,8,dist=dist)
def canto_mat(i,r): c=r.choice(((.52,.42,.27),(.44,.34,.21),(.60,.50,.34),(.36,.26,.15),(.55,.46,.30))); return noisemat('pp%d'%i,(tuple(x*.55 for x in c),c,tuple(min(1,x*1.2) for x in c)),(.3,.5,.7),6.,(.8,.98),.35,.004)
def bloque(g=.20,n=62,w=1.,h=ASP,sem=1,padre=None,mats=None,arriba=None,dobla=0.): # hojas sueltas apiladas, con bordes que no coinciden y ondas; arriba=material de la primera hoja
    r=random.Random(sem); mats=mats or [canto_mat(i,r) for i in range(5)]; nu,nv=26,34; O=[]
    ond=[(r.uniform(.6,1.6),r.uniform(.6,1.8),r.uniform(0,6),r.uniform(.4,1)) for _ in range(5)]
    for k in range(n):
        q=k/(n-1); cu=int(k/8); rc=random.Random(sem*31+cu); W_=w*(1-.03*rc.random()-.012*r.random()); H_=h*(1-.018*rc.random()-.008*r.random()); dy=rc.uniform(-.008,.008); a=q**1.5*.020; v=[];uv=[]
        for j in range(nv+1):
            for i in range(nu+1):
                u,s=i/nu,j/nv; e=(u**2)*sum(math.sin(x*u*5+y*s*6+p)*am for x,y,p,am in ond)/5*a+.0018*math.sin(u*9+s*13+k*1.7)*u; z=.004+g*q*(1-.10*math.exp(-u/.05))+e+.010*math.exp(-((1-u)/.04))*math.sin(cu*2.1+s*7)*q; v.append((u*W_,(s-.5)*H_+dy,z)); uv.append((u,s))
        f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o=pon(malla('h%d'%k,v,f,uv),arriba if (arriba and k==n-1) else mats[(cu+k%2)%len(mats)]); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=g/n*.62; s.offset=-1; o.parent=padre; O.append(o)
    return O
def tapa(g,m,padre,w=1.,h=ASP,abre=0.,sem=3,dentro=None): # cubierta de pergamino blando: tapa trasera, lomo y delantera, que puede levantarse
    nu,nv=90,60; vo=.045; P=[]; 
    L1=w+vo; tot=L1*2+g*1.35; v=[];uv=[]
    for j in range(nv+1):
        s=j/nv; y=(s-.5)*(h+.07)
        for i in range(nu+1):
            d=i/nu*tot; o_=.012*ru(d*2.4+sem,s*2.6,sem)+.004*ru(d*9,s*9,2)
            if d<L1: x,z=L1-d,-.004+max(0,o_*.4)
            elif d<L1+g*1.35: a=(d-L1)/(g*1.35); x,z=-.055*math.sin(math.pi*a)-.008,a*(g+.012)
            else: q=d-L1-g*1.35; b=math.radians(abre)*sm_(q/.35); x,z=q*math.cos(b),g+.014+q*math.sin(b)+o_*(.5+q)*1.1+.012*math.sin(s*5+1)*q
            borde=.006*ru(d*14,s*30,5); v.append((x,y+(borde if j in(0,nv) else 0),z)); uv.append((d/tot,s))
    f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o=pon(malla('tapa',v,f,uv),m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.007; s.offset=1; o.parent=padre; return o
def sm_(k): k=min(1,max(0,k)); return k*k*(3-2*k)
def vitela(n='vitela'): return noisemat(n,((.17,.115,.055),(.40,.30,.165),(.58,.47,.29)),(.28,.50,.74),1.7,(.42,.75),.55,.012,esc2=22.,esp=.4)
def padre(loc=(0,0,0),g=0): e=bpy.data.objects.new('p',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,math.radians(g)); return e
def cerrado(loc,g,grueso=.20,abre=0.,sem=1,arriba=None): e=padre(loc,g); bloque(grueso,62,sem=sem,padre=e,arriba=arriba); t=tapa(grueso,foto('cub','/tmp/voy/tx/cubierta.jpg',.55,.45,14,.4,.010),e,abre=abre); return e
def curva(u,g): return g*(1-math.exp(-u/.055))*(1-.10*u**1.5)+.012*math.sin(u*4.2) # perfil de la hoja al salir del lomo
def abierto(loc,g,izq,der,gi=.10,gd=.14,sem=2,hoja=None): # izq y der: imágenes de páginas reales
    e=padre(loc,g); r=random.Random(sem); M=[canto_mat(i+10,r) for i in range(5)]; nu,nv=70,60
    for lado,img,G in ((-1,izq,gi),(1,der,gd)):
        asp=bpy.data.images.load(PGD+img+'.jpg',check_existing=True).size; h=asp[1]/asp[0]
        for k in range(30):
            q=k/29; ult=k==29; W_=1-(0 if ult else .012*r.random()+.02*random.Random(sem+k//6).random()); v=[];uv=[]
            for j in range(nv+1):
                for i in range(nu+1): u,s=i/nu,j/nv; z=.004+curva(u,G*(.06+.94*q))+(.010*ru(u*1.6+sem,s*1.9,lado*3)+.004*math.sin(s*6+u*3+lado))*u*(.3+.7*q)+.0015*k/29; v.append((lado*u*W_,(s-.5)*h*(1 if ult else .985),z)); uv.append((u if lado>0 else 1-u,s))
            f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i)[::lado] for j in range(nv) for i in range(nu)]; o=pon(malla('a%d%d'%(lado,k),v,f,uv),foto('pg'+img,img) if ult else M[(k//6+k%2)%5]); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0016; s.offset=-1; o.parent=e; UVO.append(o) if ult else 0
    cu=pon(malla('c',[(-1.05,-.74,.0),(1.05,-.74,.0),(1.05,.74,.0),(-1.05,.74,.0)],[(0,1,2,3)]),vitela('v2'),suave=False); cu.parent=e; return e
def mesa_(m=None,tx=12,ty=8): return caja(tx,ty,.3,m or madera('mesa',(.016,.007,.004),(.062,.027,.013),.8,(.24,.55),(1.,9.,1.)),(0,1.,-.151),b=.03)
CERA=None
def candela(loc,alto=.55,r=.075,plato=True,en=9.,gasta=.5): # vela de cera con goterones, mecha y llama (la llama se dibuja luego en 2D sobre la mecha)
    global CERA
    CERA=CERA or mat('cera',(.80,.66,.42),.38,esp=.4); b=CERA.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.55; b.inputs['Subsurface Radius'].default_value=(.10,.045,.015); b.inputs['Emission Color'].default_value=(1.,.34,.06,1); b.inputs['Emission Strength'].default_value=.05
    x,y,z0=loc; z0+=.05 if plato else 0; n=64; v=[];f=[]; Rr=random.Random(int(x*100)); go=[(Rr.uniform(0,6.28),Rr.uniform(.2,.95),Rr.uniform(.10,.22)) for _ in range(9)]; nz=40
    for j in range(nz+1):
        t=j/nz; z=z0+alto*t
        for i in range(n):
            a=6.2832*i/n; k=1+.05*(1-t)**2+.02*ru(math.cos(a),math.sin(a),t*3); 
            for ga,gl,gw in go: da=(a-ga+3.1416)%6.2832-3.1416; k+=.20*math.exp(-(da/gw)**2)*(1 if t>1-gl else math.exp(-((1-gl-t)/.03)**2))*(.7+.5*math.exp(-((t-(1-gl))/.06)**2))
            v.append((x+r*k*math.cos(a),y+r*k*math.sin(a),z+(.018*math.sin(a*2+1) if j==nz else 0)))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(nz) for i in range(n)]; k0=len(v); v.append((x,y,z0+alto-.022)); f+=[(nz*n+i,nz*n+(i+1)%n,k0) for i in range(n)]; pon(malla('vela',v,f),CERA)
    pon(tubo([(x,y,z0+alto-.03),(x+.002,y,z0+alto+.015),(x+.010,y,z0+alto+.040)],.0055,8,'mecha'),mat('mecha',(.012,.009,.008),.95))
    if plato: la=laton(); pon(torno('plato',[(0,0),(.26,0),(.30,.030),(.315,.034),(.31,.045),(.26,.018),(.11,.016),(.105,.06),(.092,.062),(.088,.03),(0,.03)]),la,(x,y,loc[2]))
    l=punto((x+.008,y,z0+alto+.12),en,(1.,.50,.19),.035); MECHA.append((x+.010,y,z0+alto+.040)); return l
MECHA=[]; UVO=[]
def uvpase(nom,w=2160,h=1215): # mapa pantalla→papel (u,v,nº de hoja) de cada lámina, para escribir o borrar encima fotograma a fotograma
    s=bpy.context.scene; ne=bpy.data.materials.new('neg'); ne.use_nodes=True; n=ne.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); o_=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(e.outputs[0],o_.inputs[0])
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        m=ne
        if o in UVO:
            m=bpy.data.materials.new('uv'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new('ShaderNodeTexCoord'); x=n.nodes.new('ShaderNodeSeparateXYZ'); c=n.nodes.new('ShaderNodeCombineXYZ'); c.inputs[2].default_value=(UVO.index(o)+1)/8; e=n.nodes.new('ShaderNodeEmission'); q=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(t.outputs['UV'],x.inputs[0]); n.links.new(x.outputs[0],c.inputs[0]); n.links.new(x.outputs[1],c.inputs[1]); n.links.new(c.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],q.inputs[0])
        o.data=o.data.copy() if o.data.users>1 else o.data; o.data.materials.clear(); o.data.materials.append(m)
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.hide_render=True
    bpy.context.view_layer.material_override=None
    if s.world: s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0,0,0,1)
    s.render.engine='CYCLES'; s.view_settings.view_transform='Raw'; c=s.camera.data; c.dof.use_dof=False; s.cycles.samples=4; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01
    s.render.use_compositing=False; s.render.use_sequencer=False; s.render.image_settings.file_format='OPEN_EXR'; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.image_settings.color_depth='32'; f='/tmp/m/m3/%s_uv.exr'%nom; s.render.filepath=f; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(f); q.colorspace_settings.name='Non-Color'; x=np.empty(w*h*4,np.float32); q.pixels.foreach_get(x); np.save('/tmp/m/m3u/%s.npy'%nom,x.reshape(h,w,4)[::-1,:,:3]); os.remove(f)
def fuera(nom,luces,**k): # guarda además dónde cae cada mecha en la imagen
    from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); s=bpy.context.scene; c=s.camera; q=[]
    for m in MECHA: a=wc(s,c,Vector(m)); b=wc(s,c,Vector(m)+Vector((0,0,.17))); q.append((a.x,1-a.y,abs(b.y-a.y),a.z))
    json.dump(q,open('/tmp/m/m3/%s_mecha.json'%nom,'w')); os.environ.get('SOLOUV') or dispara(nom,luces,**k); os.makedirs('/tmp/m/m3u',exist_ok=True); PV or uvpase(nom)
