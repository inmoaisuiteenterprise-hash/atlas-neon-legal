# mesa3d.py: mesas fotorrealistas (Cycles). Todo modelado aquí; los papeles son documentos reales de dominio público. Salen: una imagen por luz (EXR lineal), profundidad y cámara.
import bpy,math,random,os,sys,numpy as np
from mathutils import Vector
T='/tmp/m/tex/'
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,col=(.5,.5,.5),rug=.5,met=0.,img=None,esp=.5,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; b.inputs['Specular IOR Level'].default_value=esp
    if img: t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); t.interpolation='Cubic'; L.new(t.outputs[0],b.inputs['Base Color'])
    return m
def _nodo(m,tipo,**k):
    n=m.node_tree.nodes.new(tipo)
    for a,v in k.items():
        if a in n.inputs: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
def rugoso(m,esc=200,fz=.15,det=6,rango=None,dist=.002):
    L=m.node_tree.links; b=m.node_tree.nodes['Principled BSDF']; co=_nodo(m,'ShaderNodeTexCoord'); n=_nodo(m,'ShaderNodeTexNoise',Scale=esc,Detail=det); L.new(co.outputs['Object'],n.inputs['Vector']); bu=_nodo(m,'ShaderNodeBump',Strength=fz,Distance=dist); L.new(n.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    if rango: r=_nodo(m,'ShaderNodeMapRange'); r.inputs['To Min'].default_value,r.inputs['To Max'].default_value=rango; r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; n2=_nodo(m,'ShaderNodeTexNoise',Scale=esc*.05,Detail=8); L.new(co.outputs['Object'],n2.inputs['Vector']); L.new(n2.outputs[0],r.inputs['Value']); L.new(r.outputs[0],b.inputs['Roughness'])
    return m
def madera(n='madera',a=(.050,.024,.012),b=(.13,.066,.032),esc=1.,rug=(.28,.62),eje=(1.,14.,1.),tablas=True):
    m=bpy.data.materials.new(n); m.use_nodes=True; L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; co=_nodo(m,'ShaderNodeTexCoord'); mp=_nodo(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=[e*esc for e in eje]; L.new(co.outputs['Object'],mp.inputs[0])
    n1=_nodo(m,'ShaderNodeTexNoise',Scale=1.6,Detail=12,Roughness=.62,Distortion=.9); L.new(mp.outputs[0],n1.inputs['Vector']); mp2=_nodo(m,'ShaderNodeMapping'); mp2.inputs['Scale'].default_value=[e*esc*v for e,v in zip(eje,(1.,9.,1.))]; L.new(co.outputs['Object'],mp2.inputs[0]); n2=_nodo(m,'ShaderNodeTexNoise',Scale=2.2,Detail=8,Roughness=.7); L.new(mp2.outputs[0],n2.inputs['Vector'])
    r=_nodo(m,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].position=.70; r.color_ramp.elements[1].color=(*b,1); L.new(n1.outputs[0],r.inputs[0]); mu=_nodo(m,'ShaderNodeMixRGB',blend_type='MULTIPLY'); mu.inputs[0].default_value=.75; L.new(r.outputs[0],mu.inputs[1]); r2=_nodo(m,'ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.35; r2.color_ramp.elements[0].color=(.35,.33,.3,1); r2.color_ramp.elements[1].position=.6; r2.color_ramp.elements[1].color=(1,1,1,1); L.new(n2.outputs[0],r2.inputs[0]); L.new(r2.outputs[0],mu.inputs[2]); L.new(mu.outputs[0],p.inputs['Base Color'])
    ra=_nodo(m,'ShaderNodeMapRange'); ra.inputs['From Min'].default_value=.3; ra.inputs['From Max'].default_value=.7; ra.inputs['To Min'].default_value,ra.inputs['To Max'].default_value=rug; n3=_nodo(m,'ShaderNodeTexNoise',Scale=1.1,Detail=9); L.new(co.outputs['Object'],n3.inputs['Vector']); L.new(n3.outputs[0],ra.inputs[0]); L.new(ra.outputs[0],p.inputs['Roughness'])
    bu=_nodo(m,'ShaderNodeBump',Strength=.35,Distance=.02); L.new(n2.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],p.inputs['Normal']); return m
def pon(o,m,loc=(0,0,0),rot=(0,0,0),suave=True):
    o.data.materials.clear(); o.data.materials.append(m); o.location=loc; o.rotation_euler=[math.radians(r) for r in rot]
    if suave: [setattr(p,'use_smooth',True) for p in o.data.polygons]
    return o
def malla(n,v,f,uv=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); 
    if uv is not None: l=me.uv_layers.new(); [setattr(l.data[i],'uv',uv[lo.vertex_index]) for i,lo in enumerate(me.loops)]
    me.update(); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); return o
def torno(n,perfil,seg=96): # sólido de revolución: perfil [(r,z)]
    v=[];f=[];k=len(perfil)
    for i in range(seg): a=2*math.pi*i/seg; v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in perfil]
    for i in range(seg):
        for j in range(k-1): a=i*k+j; b=((i+1)%seg)*k+j; f.append((a,b,b+1,a+1))
    return malla(n,v,f)
def bisel(o,w=.02,s=3): m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=s; m.limit_method='ANGLE'; return o
def caja(sx,sy,sz,m,loc,rot=(0,0,0),b=.03): bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bisel(o,b); return pon(o,m,loc,rot,True)
def papel(img,ancho,loc=(0,0,0),giro=0,onda=.05,rizo=.25,sem=1,n=90,alto=None,dobl=(),rug=.85,trans=.12): # papel con ondas, esquinas levantadas y dobleces
    im=bpy.data.images.load(T+img,check_existing=True); w=ancho; h=alto or ancho*im.size[1]/im.size[0]; r=random.Random(sem); fa=[(r.uniform(.4,1.6),r.uniform(.4,1.6),r.uniform(0,6),r.uniform(.3,1)) for _ in range(6)]; cor=[r.uniform(0,1)*rizo for _ in range(4)]; v=[];uv=[];f=[]; ny=max(8,int(n*h/w))
    for j in range(ny+1):
        for i in range(n+1):
            u,q=i/n,j/ny; z=sum(a*math.sin(x*u*6+y*q*6+p) for x,y,p,a in fa)/6*onda; z+=sum(c*max(0,1-math.hypot(u-cu,(q-cv)*h/w)/.34)**2 for c,(cu,cv) in zip(cor,((0,0),(1,0),(0,1),(1,1))))
            for e,d,am in dobl: s=(u if e=='x' else q)-d; z+=am*math.exp(-abs(s)*w/.55)
            v.append(((u-.5)*w,(q-.5)*h,z+onda+.012)); uv.append((u,q))
    for j in range(ny):
        for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
    o=malla('papel',v,f,uv); m=mat('p_'+img+str(sem),rug=rug,img=T+img,esp=.25); rugoso(m,38,.22,8,dist=.01); 
    if trans: m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0
    pon(o,m,loc,(0,0,giro)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.008; return o
def libro_abierto(izq,der,anch,loc,giro=0,grosor=.55,cuero=(.06,.022,.012),sem=1): # dos bloques de hojas curvadas hacia el lomo
    im=bpy.data.images.load(T+der,check_existing=True); h=anch*im.size[1]/im.size[0]; e=bpy.data.objects.new('libro',None); bpy.context.collection.objects.link(e); n=60
    canto=mat('canto',(.60,.50,.36),.9); rugoso(canto,(90),.8,3,dist=.01)
    def z(u): return grosor*(.50+.50*math.sin(math.pi*min(1,u*1.25+.02))**.7 if u<.4 else 1)*(1-.16*max(0,u-.35)**1.3)
    for lado,img in ((-1,izq),(1,der)):
        g=grosor*(1.0 if lado>0 else .8); v=[];uv=[];f=[]
        for i in range(n+1):
            u=i/n; zz=z(u)*g/grosor
            for q in (0,1): v.append((lado*(u*anch+.02),(q-.5)*h,zz)); uv.append((u if lado>0 else 1-u,q))
        for i in range(n): a=2*i; f.append((a,a+2,a+3,a+1) if lado>0 else (a,a+1,a+3,a+2))
        o=malla('pag',v,f,uv); m=mat('pg'+img,rug=.85,img=T+img,esp=.2); rugoso(m,45,.18,8,dist=.01); pon(o,m); o.parent=e
        v=[];f=[]
        for i in range(n+1): u=i/n; zz=z(u)*g/grosor-.004; v+=[(lado*(u*anch+.02),-.5*h+.01,.05),(lado*(u*anch+.02),-.5*h+.01,zz),(lado*(u*anch+.02),.5*h-.01,.05),(lado*(u*anch+.02),.5*h-.01,zz)]
        for i in range(n): a=4*i; f+=[(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6)]
        a=4*n; f.append((a,a+2,a+3,a+1)); o=malla('canto',v,f); pon(o,canto,suave=False); o.parent=e
        # capas sueltas de hojas, para que el canto no sea liso
        r=random.Random(sem+lado)
        for c in range(7): zz=.08+(z(1)*g/grosor-.12)*c/7; d=r.uniform(.0,.045); o=caja(.05,h-.02*r.random(),.012,canto,(lado*(anch+.02+d-.02),0,zz),b=.003); o.parent=e
    cu=mat('cuero',cuero,.45); rugoso(cu,30,.5,8,(.35,.65),.02); o=caja(2*anch+.35,h+.22,.05,cu,(0,0,.025),b=.02); o.parent=e; e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def libro(sx,sy,sz,loc,giro=0,col=(.07,.025,.014),sem=1): # libro cerrado
    e=bpy.data.objects.new('l',None); bpy.context.collection.objects.link(e); cu=mat('cu%d'%sem,col,.5); rugoso(cu,46,.34,10,(.42,.78),.010); ca=mat('ca%d'%sem,(.55,.45,.32),.9); mp=rugoso(ca,60,.7,2,dist=.01); oro=mat('oro%d'%sem,(.55,.36,.13),.35,1.)
    for o in (caja(sx,sy,.05,cu,(0,0,.025),b=.02),caja(sx,sy,.05,cu,(0,0,sz-.025),b=.02),caja(.06,sy,sz,cu,(-sx/2,0,sz/2),b=.025),caja(sx-.14,sy-.14,sz-.1,ca,(-.02,0,sz/2),b=.004)): o.parent=e
    for q in (-.36,-.18,.18,.36): o=caja(.075,.05,sz+.01,cu,(-sx/2-.012,q*sy,sz/2),b=.02); o.parent=e
    for q in (-.30,.30): o=caja(.066,.012,sz*.9,oro,(-sx/2-.002,q*sy,sz/2),b=.002); o.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def laton(n='laton'):
    import real; m=mat(n); real.laton_viejo(m); return m
def brujula(loc,r=.62,giro=20,tapa=True):
    e=bpy.data.objects.new('br',None); bpy.context.collection.objects.link(e); la=laton(); P=[(0,0),(r*.96,0),(r,.03),(r,.20),(r*1.03,.22),(r*1.03,.27),(r*.95,.29),(r*.92,.27),(r*.92,.16),(0,.16)]; o=pon(torno('caja',P),la); o.parent=e; bisel(o,.006,2)
    d=malla('rosa',[(0,0,0)]+[(r*.93*math.cos(i*math.pi/48),r*.93*math.sin(i*math.pi/48),0) for i in range(96)],[(0,i+1,(i+1)%96+1) for i in range(96)],[(.5,.5)]+[(.5+.5*math.cos(i*math.pi/48),.5+.5*math.sin(i*math.pi/48)) for i in range(96)]); pon(d,mat('rosa',rug=.8,img=T+'rosa.png'),(0,0,.17)); d.parent=e
    ag=malla('aguja',[(0,r*.80,0),(.055,0,.0),(0,0,.03),(-.055,0,0),(0,-r*.80,0)],[(0,3,2),(0,2,1),(4,1,2),(4,2,3)]); az=mat('acero',(.10,.13,.20),.22,1.); pon(ag,az,(0,0,.215),(0,0,24),False); ag.parent=e; o=pon(torno('eje',[(0,.18),(.05,.18),(.04,.245),(0,.255)]),la); o.parent=e
    vi=mat('vidrio',(1,1,1),.02); vi.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1; vi.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.25; o=pon(torno('v',[(0,.272),(r*.6,.268),(r*.92,.255),(r*.92,.25),(0,.262)]),vi); o.parent=e; o.visible_shadow=False
    if tapa: o=pon(torno('t',[(0,0),(r,0),(r*1.02,.03),(r*1.02,.10),(r*.97,.10),(r*.95,.04),(0,.03)]),la,(0,r*1.05,.42),(68,0,0)); o.parent=e; o=pon(torno('an',[(r*.16+.03*math.cos(a),.03*math.sin(a)) for a in np.linspace(0,2*math.pi,14)]),la,(0,-r*1.18,.12),(12,0,0)); o.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def catalejo(loc,giro=0,L=3.6,sube=0):
    e=bpy.data.objects.new('ca',None); bpy.context.collection.objects.link(e); la=laton(); cu=mat('cuerocat',(.035,.014,.009),.42); rugoso(cu,26,.55,8,(.3,.6),.02); z=0
    for i,(r,l) in enumerate(((.30,1.9),(.255,1.0),(.215,.7))):
        o=pon(torno('tubo%d'%i,[(r*.9,z),(r,z),(r,z+.10),(r*.985,z+.11),(r*.985,z+l-.11),(r*1.0,z+l-.10),(r*1.06,z+l-.09),(r*1.06,z+l-.02),(r*1.0,z+l),(r*.8,z+l)]),la if i else cu); o.parent=e
        if not i:
            for q in (0.,l-.16): o=pon(torno('ar',[(r*.95,z+q),(r*1.10,z+q),(r*1.13,z+q+.05),(r*1.10,z+q+.16),(r*.95,z+q+.16)]),la); o.parent=e
        z+=l
    o=pon(torno('oc',[(.05,z),(.24,z),(.27,z+.04),(.26,z+.10),(.10,z+.12),(.07,z+.05)]),la); o.parent=e; len_=mat('lente',(.03,.05,.07),.05); o=pon(torno('le',[(0,.05),(.27,.03)]),len_); o.parent=e
    e.location=loc; e.rotation_euler=(math.radians(90-sube),0,math.radians(giro)); return e
def cerilla(loc,giro=0,L=.95,quem=False):
    e=bpy.data.objects.new('ce',None); bpy.context.collection.objects.link(e); o=caja(L,.045,.045,madera('mf',(.42,.28,.15),(.62,.45,.26),6),(0,0,.03),b=.004); o.parent=e; bpy.ops.mesh.primitive_uv_sphere_add(radius=.05); o=bpy.context.object; o.scale=(1.6,1,1); pon(o,rugoso(mat('fos',(.02,.018,.018) if quem else (.23,.035,.02),.8),60,.7,4,dist=.01),(L/2,0,.035)); o.parent=e; e.location=loc; e.rotation_euler=(0,0,math.radians(giro)); return e
def pluma(loc,giro=0):
    m=mat('lapiz',(.06,.022,.012),.35); o=pon(torno('la',[(0,-1.1),(.045,-1.1),(.047,-1.0),(.047,.85),(.012,1.08),(0,1.1)],6),m,loc,(90,0,giro),False); return o
def lampara(loc,z=6,radio=.35,en=400,col=(1,.68,.38),mira=None,tipo='AREA',cono=None):
    d=bpy.data.lights.new('l',tipo); d.energy=en; d.color=col
    if tipo=='AREA': d.shape='DISK'; d.size=radio*2
    else: d.shadow_soft_size=radio
    if cono: d.spot_size=math.radians(cono); d.spot_blend=.6
    o=bpy.data.objects.new('l',d); o.location=(*loc,z); bpy.context.collection.objects.link(o); m=Vector(mira or (0,0,0)); o.rotation_euler=(m-o.location).to_track_quat('-Z','Y').to_euler(); return o
def camara(pos,mira,mm=50,f=None,foco=None,rol=0):
    c=bpy.data.cameras.new('c'); c.lens=mm; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=pos; q=(Vector(mira)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); o.rotation_euler=q; o.rotation_euler.rotate_axis('Z',math.radians(rol)); bpy.context.scene.camera=o; c.clip_end=500
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(foco or mira)-Vector(pos)).length
    return o
def saca(nom,luces,w=2880,h=1620,spp=96,amb=(.010,.016,.026),motor='CYCLES'):
    """luces: {nombre:[objetos luz]}; una imagen por grupo, más el ambiente, y la profundidad"""
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.max_bounces=6; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'
    wo=s.world or bpy.data.worlds.new('w'); s.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes.get('Background') or wo.node_tree.nodes.new('ShaderNodeBackground'); todas=[l for v in luces.values() for l in v]; O=os.environ.get('M3','/tmp/m/m3/'); os.makedirs(O,exist_ok=True)
    import time
    if os.environ.get('PARCHE'): return parche(nom,luces,w,h,O,amb,bg,todas)
    for g,ls in luces.items():
        t=time.time(); [setattr(l,'hide_render',l not in ls) for l in todas]; bg.inputs[0].default_value=(*(amb if g=='amb' else (0,0,0)),1); s.render.filepath=O+f'{nom}_{g}.exr'; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(s.render.filepath); q.colorspace_settings.name='Non-Color'; x=np.empty(w*h*4,np.float32); q.pixels.foreach_get(x); np.save(O+f'{nom}_{g}.npy',x.reshape(h,w,4)[::-1,:,:3].astype(np.float16)); bpy.data.images.remove(q); os.remove(s.render.filepath); print('LISTO',nom,g,round(time.time()-t),flush=True)
    prof(nom,w,h)
def parche(nom,luces,w,h,O,amb,bg,todas): # recalcula solo la zona de la pizarra y de la tabla, y la injerta en la imagen ya hecha
    import time,cv2; from bpy_extras.object_utils import world_to_camera_view as wc; s=bpy.context.scene; bpy.context.view_layer.update(); P=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and any(k.material and (k.material.name.startswith('pizpizarra') or k.material.name=='tb') for k in o.material_slots): P.append([wc(s,s.camera,o.matrix_world@v.co) for v in o.data.vertices])
    s.render.use_border=True; s.render.use_crop_to_border=False
    for p in P:
        x0,x1,y0,y1=[f(q[i] for q in p) for i,f in ((0,min),(0,max),(1,min),(1,max))]; m=.012; x0,x1,y0,y1=max(0,x0-m),min(1,x1+m),max(0,y0-m),min(1,y1+m)
        if x1<=x0 or y1<=y0: continue
        s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1; M=np.zeros((h,w),np.float32); M[int((1-y1)*h)+6:int((1-y0)*h)-6,int(x0*w)+6:int(x1*w)-6]=1; M=cv2.blur(M,(11,11))[...,None]
        for g,ls in luces.items():
            t=time.time(); [setattr(l,'hide_render',l not in ls) for l in todas]; bg.inputs[0].default_value=(*(amb if g=='amb' else (0,0,0)),1); s.render.filepath=O+f'{nom}_{g}_p.exr'; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(s.render.filepath); q.colorspace_settings.name='Non-Color'; x=np.empty(w*h*4,np.float32); q.pixels.foreach_get(x); x=x.reshape(h,w,4)[::-1,:,:3]; bpy.data.images.remove(q); os.remove(s.render.filepath)
            v=np.load(O+f'{nom}_{g}.npy').astype(np.float32); np.save(O+f'{nom}_{g}.npy',(v*(1-M)+x*M).astype(np.float16)); print('PARCHE',nom,g,[round(q,2) for q in (x0,x1,y0,y1)],round(time.time()-t),flush=True)
def prof(nom,w,h):
    """profundidad exacta por píxel: la escena entera pintada con su distancia, una muestra por píxel, sin desenfoque y sin la llama"""
    O=os.environ.get('M3','/tmp/m/m3/'); s=bpy.context.scene; m=bpy.data.materials.new('zz'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); c=n.nodes.new('ShaderNodeCameraData'); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(c.outputs['View Z Depth'],e.inputs['Strength']); n.links.new(e.outputs[0],o.inputs['Surface']); m.cycles.emission_sampling='NONE'
    for b in bpy.data.objects:
        if b.type=='LIGHT' or any(k.material and k.material.name.startswith('llama') for k in b.material_slots): b.hide_render=True
    s.view_layers[0].material_override=m; s.cycles.samples=1; s.cycles.max_bounces=0; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; s.camera.data.dof.use_dof=False; s.render.engine='CYCLES'; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'; s.render.image_settings.color_mode='RGB'
    f=O+nom+'_zz.exr'; s.render.filepath=f; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(f); q.colorspace_settings.name='Non-Color'; x=np.empty(w*h*4,np.float32); q.pixels.foreach_get(x); Z=x.reshape(h,w,4)[::-1,:,0].copy(); Z[Z<.01]=200; bpy.data.images.remove(q); os.remove(f); np.save(O+nom+'_z.npy',Z); print('PROF',nom,Z.min(),Z.max(),flush=True)
if os.environ.get('SOLOZ'):
    def saca(nom,luces,w=2880,h=1620,*a,**k): prof(nom,w,h)
